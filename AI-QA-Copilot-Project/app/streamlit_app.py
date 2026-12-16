"""QA Copilot web UI (Module 11). Run from the project root:  streamlit run app/streamlit_app.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from copilot import analysis, testgen, triage  # noqa: E402
from copilot.llm import LLM  # noqa: E402
from copilot.rag import qa  # noqa: E402
from copilot.rag.index import build_index, retrieve  # noqa: E402
from copilot.tracing import Tracer, summarise  # noqa: E402

st.set_page_config(page_title="AI QA Copilot", layout="wide")
llm = LLM()

SAMPLE_REQ = ("REQ-06 Checkout requires first name, last name and postal code. Missing values show "
              "'Error: First Name is required', 'Error: Last Name is required' or 'Error: Postal Code is required'.")
SAMPLE_EVIDENCE = ("Test TC-004 failed on Chrome 131 as problem_user. Steps: added Sauce Labs Backpack, opened cart, "
                   "Checkout, typed first name Asha, last name Rao, postal 560001, clicked Continue.\n"
                   "AssertionError: expected overview page, got 'Error: Last Name is required'. "
                   "Reporter: asha.rao@example.com")


def run_safely(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as error:  # noqa: BLE001 - show any API/auth error in the UI instead of crashing
        st.error(f"{type(error).__name__}: {error}. Check `ant auth login` or ANTHROPIC_API_KEY.")
        return None


st.title("AI QA Copilot")
st.caption("Requirements → questions → test cases → automated tests → agent runs → bug reports, with evals and cost tracking.")
tabs = st.tabs(["Ask the docs", "Requirement → test cases", "Automate", "Plain-English agent",
                "Bug triage", "Evals & traces"])

with tabs[0]:
    st.subheader("Grounded Q&A over the knowledge base")
    if st.button("Rebuild index"):
        st.success(f"Indexed {build_index()} chunks from knowledge/")
    question = st.text_input("Question", "What error is shown when the postal code is missing?")
    col1, col2 = st.columns(2)
    if col1.button("Search only (free)"):
        st.dataframe(pd.DataFrame(retrieve(question)), use_container_width=True)
    if col2.button("Ask (uses AI)"):
        result = run_safely(qa.ask, question, llm)
        if result:
            st.markdown(f"**Answer:** {result['answer']}")
            st.write("Citations:", result["citations"], "Enough context:", result["enough_context"])
            if result["invalid_citations"]:
                st.error(f"Citations that were never retrieved (hallucinated): {result['invalid_citations']}")
            if result["input_check"].masked:
                st.info(f"Masked before sending: {result['input_check'].masked}")
            with st.expander("Retrieved chunks"):
                st.dataframe(pd.DataFrame(result["chunks"]), use_container_width=True)

with tabs[1]:
    st.subheader("Analyse a requirement, then generate test cases")
    requirement = st.text_area("Requirement", SAMPLE_REQ, height=120)
    count = st.slider("Number of test cases", 5, 25, 10)
    if st.button("Analyse requirement"):
        result, _ = run_safely(analysis.analyse, requirement, llm) or (None, None)
        if result:
            st.write("**Questions**", [f"{'BLOCKING: ' if q.blocking else ''}{q.question}" for q in result.questions])
            st.write("**Ambiguities**", result.ambiguities)
            st.write("**Missing scenarios**", result.missing_scenarios)
    if st.button("Generate test cases"):
        suite, _ = run_safely(testgen.generate_test_cases, requirement, llm, count) or (None, None)
        if suite:
            st.session_state["suite"] = suite
    suite = st.session_state.get("suite")
    if suite:
        st.dataframe(pd.DataFrame(testgen.to_rows(suite)), use_container_width=True)
        st.download_button("Excel", testgen.to_excel(suite), "test_cases.xlsx")
        st.download_button("Gherkin .feature", testgen.to_gherkin(suite), "generated.feature")
        if suite.questions:
            st.write("**Questions**", suite.questions)

with tabs[2]:
    st.subheader("Generate Playwright code → static checks → real run → keep only passing tests")
    suite = st.session_state.get("suite")
    if not suite:
        st.info("Generate test cases in the previous tab first.")
    else:
        chosen = st.multiselect("Cases to automate (max 3)", [t.id for t in suite.test_cases], max_selections=3)
        if st.button("Automate selected"):
            for case in [t for t in suite.test_cases if t.id in chosen]:
                with st.spinner(f"{case.id}: generating and running..."):
                    outcome = run_safely(testgen.generate_check_run, case, llm)
                if outcome:
                    st.markdown(f"**{case.id}: {outcome['status'].upper()}**")
                    if outcome.get("problems"):
                        st.error("Rejected by static checks: " + "; ".join(outcome["problems"]))
                    if outcome.get("code"):
                        st.code(outcome["code"], language="python")
                    if outcome.get("output"):
                        with st.expander("pytest output"):
                            st.text(outcome["output"])

with tabs[3]:
    st.subheader("Run a plain-English test with a browser agent")
    name = st.text_input("Test name", "Postal code required")
    steps = st.text_area("Steps and expected result", "1. Open https://www.saucedemo.com and log in as standard_user / "
                         "secret_sauce\n2. Add Sauce Labs Backpack, open the cart, click Checkout\n3. Enter Asha and Rao, "
                         "leave postal code empty, click Continue\nExpected: \"Error: Postal Code is required\" is shown",
                         height=130)
    if st.button("Run agent"):
        from copilot.agents.runner import run_suite
        with st.spinner("Agent running (headless browser)..."):
            results = run_safely(run_suite, [{"name": name, "steps": steps}], llm)
        if results:
            r = results[0]
            st.markdown(f"**{r['status'].upper()}**: {r['reason']} ({r['steps']} steps, {r['seconds']} s, {r['tokens']} tokens)")
            st.dataframe(pd.DataFrame(r["log"]), use_container_width=True)

with tabs[4]:
    st.subheader("Draft a bug report and find duplicates")
    evidence = st.text_area("Failure evidence (logs are masked before sending)", SAMPLE_EVIDENCE, height=140)
    if st.button("Find similar known bugs (free)"):
        st.dataframe(pd.DataFrame(triage.find_duplicates(evidence[:300], evidence)), use_container_width=True)
    if st.button("Draft bug report (uses AI)"):
        drafted = run_safely(triage.draft_bug_report, evidence, llm)
        if drafted and drafted[0]:
            report, checked = drafted
            st.json(report.model_dump())
            st.info(f"Masked before sending: {checked.masked or 'nothing'}")
            st.write("Possible duplicates:", triage.find_duplicates(report.title, report.actual))

with tabs[5]:
    st.subheader("Cost and latency per feature (from .data/traces.jsonl)")
    events = Tracer().read()
    if events:
        st.dataframe(pd.DataFrame(summarise(events)).T, use_container_width=True)
        st.caption(f"Total cost so far: ${sum(e.get('cost_usd', 0) for e in events):.4f}")
        with st.expander("Last 20 calls"):
            st.dataframe(pd.DataFrame(events[-20:]), use_container_width=True)
    else:
        st.info("No AI calls traced yet.")
    report = Path(__file__).resolve().parent.parent / "reports" / "eval_report.json"
    if report.exists():
        metrics = json.loads(report.read_text(encoding="utf-8"))
        st.subheader("Latest eval report")
        st.write("Failed gates:", metrics.get("failed_gates") or "none")
        st.json({k: v for k, v in metrics.items() if not isinstance(v, (list, dict))})
    else:
        st.info("Run `python -m evals.run_evals` to create an eval report.")
