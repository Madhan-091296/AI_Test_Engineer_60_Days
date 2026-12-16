"""Multi-step AI pipeline with a human in the loop (Module 7).

requirement -> analyse -> [human: continue despite blocking questions?] -> generate test cases
-> [human: pick cases to automate] -> generate + check + run Playwright tests -> draft bugs for failures
-> markdown report.  Each LLM step is a separate, focused call; running tests is plain code."""
from dataclasses import dataclass, field
from typing import Callable

from copilot import analysis, testgen, triage
from copilot.llm import LLM
from copilot.schemas import TestCase


@dataclass
class Approvals:
    """Human decisions, injected so the CLI, the UI and tests can each provide them."""
    continue_with_open_questions: Callable[[list[str]], bool]
    choose_cases_to_automate: Callable[[list[TestCase]], list[TestCase]]


@dataclass
class PipelineResult:
    stopped_reason: str = ""
    analysis: object = None
    test_suite: object = None
    automation: list[dict] = field(default_factory=list)
    bugs: list[dict] = field(default_factory=list)


def run(requirement: str, llm: LLM, approvals: Approvals, max_automated: int = 3,
        run_case: Callable[[TestCase, LLM], dict] = testgen.generate_check_run) -> PipelineResult:
    result = PipelineResult()

    result.analysis, _ = analysis.analyse(requirement, llm)
    if result.analysis is None:
        result.stopped_reason = "Analysis declined by the model"
        return result
    blocking = [q.question for q in result.analysis.questions if q.blocking]
    if blocking and not approvals.continue_with_open_questions(blocking):
        result.stopped_reason = "Stopped by the tester: blocking questions need answers first"
        return result

    result.test_suite, _ = testgen.generate_test_cases(requirement, llm)
    if result.test_suite is None or not result.test_suite.test_cases:
        result.stopped_reason = "No test cases generated"
        return result

    chosen = approvals.choose_cases_to_automate(result.test_suite.test_cases)[:max_automated]
    known_ids = {tc.id for tc in result.test_suite.test_cases}
    chosen = [c for c in chosen if c.id in known_ids]          # guardrail: only real cases

    for case in chosen:
        outcome = run_case(case, llm)
        result.automation.append(outcome)
        if outcome["status"] == "failed":
            evidence = f"Test case {case.id}: {case.title}\nExpected: {case.expected_result}\n" \
                       f"Test output:\n{outcome.get('output', '')}"
            report, _ = triage.draft_bug_report(evidence, llm)
            if report:
                result.bugs.append({"case": case.id, "report": report.model_dump(),
                                    "possible_duplicates": triage.find_duplicates(report.title, report.actual)})
    result.stopped_reason = "completed"
    return result


def to_markdown(result: PipelineResult) -> str:
    lines = ["# QA Copilot pipeline report", "", f"Status: **{result.stopped_reason}**", ""]
    if result.analysis:
        lines += ["## Open questions", *[f"- {'(blocking) ' if q.blocking else ''}{q.question}"
                                         for q in result.analysis.questions], ""]
    if result.test_suite:
        lines += ["## Test cases", "| ID | Title | Priority | Type |", "| --- | --- | --- | --- |",
                  *[f"| {t.id} | {t.title} | {t.priority} | {t.type} |" for t in result.test_suite.test_cases], ""]
    if result.automation:
        lines += ["## Automation", *[f"- {a['case']}: **{a['status']}** {a.get('path', '')}"
                                     for a in result.automation], ""]
    if result.bugs:
        lines += ["## Draft bugs (review before filing)"]
        for b in result.bugs:
            dupes = [d["id"] for d in b["possible_duplicates"] if d["likely_duplicate"]]
            lines.append(f"- {b['case']}: {b['report']['title']} ({b['report']['severity']})"
                         f"{' - possible duplicate of ' + ', '.join(dupes) if dupes else ''}")
    return "\n".join(lines)
