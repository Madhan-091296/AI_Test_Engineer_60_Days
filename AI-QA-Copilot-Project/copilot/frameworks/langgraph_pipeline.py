"""Module 13: the copilot pipeline as a LangGraph graph. Same features as copilot/pipeline.py, but with
saved state (checkpointer), two human interrupts, conditional edges and step-by-step streaming.

    START -> analyse -> [blocking?] -> review_questions (interrupt) -> generate -> choose_cases (interrupt)
          -> automate -> triage -> report -> END

Run:  python -m copilot.frameworks.langgraph_pipeline "REQ-06 Checkout requires first name, last name and postal code."
"""
import sys
import uuid
from typing import Callable, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from copilot import analysis, pipeline, testgen, triage
from copilot.llm import LLM


class State(TypedDict, total=False):
    requirement: str
    analysis: dict
    continue_with_questions: bool
    test_cases: list[dict]
    chosen_ids: list[str]
    automation: list[dict]
    bugs: list[dict]
    report: str


def build_graph(llm: LLM, run_case: Callable = testgen.generate_check_run, checkpointer=None, max_automated: int = 3):
    from copilot.schemas import RequirementAnalysis, TestCase, TestSuite

    def analyse(state: State) -> State:
        result, _ = analysis.analyse(state["requirement"], llm)
        return {"analysis": result.model_dump() if result else {"questions": []}}

    def needs_review(state: State) -> str:
        return "review_questions" if any(q["blocking"] for q in state["analysis"].get("questions", [])) else "generate"

    def review_questions(state: State) -> State:
        blocking = [q["question"] for q in state["analysis"]["questions"] if q["blocking"]]
        return {"continue_with_questions": bool(interrupt({"step": "questions", "blocking_questions": blocking}))}

    def after_review(state: State) -> str:
        return "generate" if state.get("continue_with_questions") else END

    def generate(state: State) -> State:
        suite, _ = testgen.generate_test_cases(state["requirement"], llm)
        return {"test_cases": [t.model_dump() for t in suite.test_cases] if suite else []}

    def choose_cases(state: State) -> State:
        options = [{"id": t["id"], "title": t["title"], "priority": t["priority"]} for t in state["test_cases"]]
        chosen = interrupt({"step": "choose_cases", "cases": options, "max": max_automated}) or []
        known = {t["id"] for t in state["test_cases"]}
        return {"chosen_ids": [c for c in chosen if c in known][:max_automated]}   # guardrail: only real ids

    def automate(state: State) -> State:
        cases = {t["id"]: TestCase(**t) for t in state["test_cases"]}
        return {"automation": [run_case(cases[i], llm) for i in state.get("chosen_ids", [])]}

    def triage_failures(state: State) -> State:
        bugs = []
        for outcome in state.get("automation", []):
            if outcome["status"] == "failed":
                report, _ = triage.draft_bug_report(f"Test {outcome['case']} failed.\n{outcome.get('output', '')}", llm)
                if report:
                    bugs.append({"case": outcome["case"], "report": report.model_dump(),
                                 "possible_duplicates": triage.find_duplicates(report.title, report.actual)})
        return {"bugs": bugs}

    def report(state: State) -> State:
        result = pipeline.PipelineResult(
            stopped_reason="completed",
            analysis=RequirementAnalysis(**state["analysis"]) if state["analysis"].get("explicit_rules") is not None else None,
            test_suite=TestSuite(test_cases=[TestCase(**t) for t in state["test_cases"]], questions=[]),
            automation=state.get("automation", []), bugs=state.get("bugs", []))
        return {"report": pipeline.to_markdown(result)}

    g = StateGraph(State)
    for name, fn in [("analyse", analyse), ("review_questions", review_questions), ("generate", generate),
                     ("choose_cases", choose_cases), ("automate", automate), ("triage", triage_failures),
                     ("report", report)]:
        g.add_node(name, fn)
    g.add_edge(START, "analyse")
    g.add_conditional_edges("analyse", needs_review, ["review_questions", "generate"])
    g.add_conditional_edges("review_questions", after_review, ["generate", END])
    g.add_edge("generate", "choose_cases")
    g.add_edge("choose_cases", "automate")
    g.add_edge("automate", "triage")
    g.add_edge("triage", "report")
    g.add_edge("report", END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())


def main(requirement: str):
    app = build_graph(LLM())
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    result = app.invoke({"requirement": requirement}, config)
    while "__interrupt__" in result:
        ask = result["__interrupt__"][0].value
        if ask["step"] == "questions":
            print("Blocking questions:", *ask["blocking_questions"], sep="\n  - ")
            answer = input("Continue anyway? (y/n): ").strip().lower() == "y"
        else:
            for c in ask["cases"]:
                print(f"  {c['id']} [{c['priority']}] {c['title']}")
            answer = input(f"Ids to automate (max {ask['max']}, comma separated): ").replace(" ", "").split(",")
        result = app.invoke(Command(resume=answer), config)
    print(result.get("report", "Stopped by the tester."))


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "REQ-06 Checkout requires first name, last name and postal code.")
