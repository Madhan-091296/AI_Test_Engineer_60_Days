"""Command line for every feature.  python -m copilot.cli <command> ...

  explore [app]                 capture the live element map of an app profile (free, no AI)
  index                         build the knowledge index (free)
  search "query"                vector search only (free)
  ask "question"                grounded answer with citations
  analyse "requirement"         ambiguities and questions
  generate "requirement"        test cases -> reports/test_cases.xlsx and .feature
  english [--runs N]            run data/english_tests.json with the browser agent
  duplicates "bug title"        similar known bugs (free)
  pipeline "requirement"        full pipeline with yes/no approvals
  usage                         cost and latency per feature from the trace log
"""
import argparse
import json

from copilot import analysis, config, pipeline, testgen, triage
from copilot.llm import LLM
from copilot.rag import qa
from copilot.rag.index import build_index, retrieve
from copilot.tracing import Tracer, summarise


def _approvals() -> pipeline.Approvals:
    def continue_with(questions):
        print("\nBlocking questions:\n" + "\n".join(f"  - {q}" for q in questions))
        return input("Continue anyway? (y/n): ").strip().lower() == "y"

    def choose(cases):
        for c in cases:
            print(f"  {c.id} [{c.priority}/{c.type}] {c.title}")
        ids = input("Ids to automate, comma separated (max 3, blank = none): ").replace(" ", "").split(",")
        return [c for c in cases if c.id in ids]

    return pipeline.Approvals(continue_with, choose)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command")
    p.add_argument("text", nargs="?", default="")
    p.add_argument("--runs", type=int, default=1)
    a = p.parse_args()
    out = config.ROOT / "reports"
    out.mkdir(exist_ok=True)

    if a.command == "explore":
        from copilot.explore import explore
        profile = explore(a.text or None)
        for page_path, elements in profile["pages"].items():
            print(f"{page_path}: {len(elements)} elements")
        print(f"Saved the element map in data/app_profiles/{profile['name']}.json")
    elif a.command == "index":
        print(f"Indexed {build_index()} chunks")
    elif a.command == "search":
        for c in retrieve(a.text):
            print(f"{c['distance']:.3f}  {c['id']}\n       {c['text'][:120]}")
    elif a.command == "ask":
        r = qa.ask(a.text, LLM())
        print(f"{r['answer']}\n\ncitations: {r['citations']}  invalid: {r['invalid_citations']}  "
              f"masked: {r['input_check'].masked}")
    elif a.command == "analyse":
        result, _ = analysis.analyse(a.text, LLM())
        print(result.model_dump_json(indent=2) if result else "Declined")
    elif a.command == "generate":
        suite, _ = testgen.generate_test_cases(a.text, LLM())
        if suite:
            (out / "test_cases.xlsx").write_bytes(testgen.to_excel(suite))
            (out / "test_cases.feature").write_text(testgen.to_gherkin(suite), encoding="utf-8")
            for row in testgen.to_rows(suite):
                print(f"{row['ID']} [{row['Priority']}/{row['Type']}] {row['Title']}")
            print(f"\nSaved reports/test_cases.xlsx and reports/test_cases.feature. Questions: {suite.questions}")
    elif a.command == "english":
        from copilot.agents.runner import run_suite
        tests = json.loads((config.ROOT / "data" / "english_tests.json").read_text(encoding="utf-8"))
        results = []
        for run in range(a.runs):
            for r in run_suite(tests, LLM()):
                r["run"] = run + 1
                results.append(r)
                mark = "OK" if r["status"] == r["expected"] else "!!"
                print(f"{mark} {r['status'].upper():5} {r['test']} ({r['steps']} steps, {r['seconds']} s) - {r['reason']}")
        (out / "english_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
        wrong = [r for r in results if r["status"] != r["expected"]]
        print(f"\nVerdict accuracy {len(results) - len(wrong)}/{len(results)}; "
              f"false passes {sum(r['status'] == 'pass' and r['expected'] == 'fail' for r in results)}")
    elif a.command == "duplicates":
        for d in triage.find_duplicates(a.text):
            print(f"{d['distance']:.3f} {'LIKELY ' if d['likely_duplicate'] else '       '}{d['id']} {d['title']}")
    elif a.command == "pipeline":
        result = pipeline.run(a.text, LLM(), _approvals())
        report = pipeline.to_markdown(result)
        (out / "pipeline_report.md").write_text(report, encoding="utf-8")
        print("\n" + report)
    elif a.command == "usage":
        print(json.dumps(summarise(Tracer().read()), indent=2))
    else:
        p.print_help()


if __name__ == "__main__":
    main()
