# Phase 8 Demo: Git, CI/CD, Capstone and Career (Days 42-45)

This demo puts the Phase 4, 5 and 7 projects into one Git repository and runs them in a real CI pipeline: UI and API tests on every pull request, AI offline checks on every commit, and an AI eval gate nightly that blocks a release when answer quality drops. It ends with the capstone starter template.

## Concept → file map

| Day | Concept | Where |
| --- | --- | --- |
| 42 | Git workflow: branch, commit, push, pull request, review, merge | Step 1 below |
| 42 | GitHub Actions: triggers, jobs, parallel jobs, `needs`, secrets, artifacts, schedule | [ci/github-actions.yml](ci/github-actions.yml) |
| 42 | Eval gate that blocks a release | `ai-eval-gate` job + [Phase 7 eval gate](../Phase-7-AI-Evals/tests/test_eval_gate.py) |
| 42 | Jenkins pipeline | [ci/Jenkinsfile](ci/Jenkinsfile) |
| 42 | Docker test-runner image | [docker/Dockerfile](docker/Dockerfile) |
| 43-44 | Capstone structure, results, presentation | [capstone-template/](capstone-template/) |
| 45 | Portfolio and interview story | Step 6 below |

## What the pipeline does

| Job | When | What | Cost |
| --- | --- | --- | --- |
| `ui-tests` | Every push and PR; full set nightly | Phase 4 Playwright: smoke on PRs; smoke + regression + network on main and nightly; reports and traces uploaded | Free |
| `api-tests` | Every push and PR, in parallel | Phase 5 API suite | Free |
| `ai-offline-checks` | Every push and PR | Phase 7 datasets, scoring rules and retrieval checks | Free |
| `ai-eval-gate` | Main branch, nightly, manual; only if the three jobs above pass | Phase 7 eval gate with the Claude API | About 130 API calls |

## Live demo steps

### 1. Git workflow (Day 42, 18 min)

```bash
cd "Phase-wise Demos"
git init -b main
git add .
git commit -m "Course demo projects"
# create an empty repository on GitHub, then:
git remote add origin https://github.com/<you>/ai-test-engineer-demos.git
git push -u origin main
```

Every phase folder already has a `.gitignore` (virtual environments, reports, `auth/` login state, `.env`). Show `git status` before adding: nothing secret appears.

### 2. Add the pipeline (Day 42, 14 min)

```bash
mkdir -p .github/workflows
cp Phase-8-CICD-and-Capstone/ci/github-actions.yml .github/workflows/tests.yml
git add .github && git commit -m "Add CI pipeline" && git push
```

Add the secret: repository Settings → Secrets and variables → Actions → New repository secret → `ANTHROPIC_API_KEY`. Open the **Actions** tab: three jobs run in parallel, then the eval gate.

### 3. Artifacts (Day 42, 10 min)

Open the finished run, download `ui-reports`, open `report.html`. If a test failed, download the trace and open it at https://trace.playwright.dev.

### 4. A pull request blocked by a failing test (Day 42, 14 min)

```bash
git switch -c break-a-test
# edit Phase-4-Playwright-Framework/tests/test_shopping.py: change "Total: $32.39" to "Total: $99.99"
git commit -am "Break a test on purpose" && git push -u origin break-a-test
```

Open a pull request: the `ui-tests` check goes red. Turn on branch protection (Settings → Branches → require status checks to pass): the Merge button is now blocked. Revert the change, push, and watch it turn green.

### 5. The eval gate blocks a bad prompt (Day 42, 10 min)

Run the workflow manually (Actions → Tests → Run workflow) after changing `PROMPT_VERSION: v1` to `v2` in the workflow on a branch. The `ai-eval-gate` job fails with the failing cases listed: the "friendlier" prompt cannot ship.

### 6. Docker and Jenkins (Day 42, 10 min)

```bash
docker build -f Phase-8-CICD-and-Capstone/docker/Dockerfile -t saucedemo-tests .
docker run --rm saucedemo-tests
```

Same browsers and libraries on every machine. Then read the [Jenkinsfile](ci/Jenkinsfile) next to the GitHub workflow: same stages, different syntax.

### 7. Capstone kick-off (Days 43-44)

Copy [capstone-template/](capstone-template/) into a new repository. Fill the README as you build, and `docs/results.md` with measured numbers only. Present with the 8-minute structure from the Day 44 notes.

### 8. Portfolio (Day 45)

Pin these repositories on GitHub: your capstone, the Phase 4 framework (extended with your own tests), and the Phase 7 eval project. Use each README's numbers in your resume bullets, for example:

> Built a Playwright + Pytest framework (19 tests, parallel, traces) running in GitHub Actions on every pull request.

> Designed a 30-case golden dataset and a Pytest eval gate for a RAG support bot that blocks prompt changes which reduce answer quality.

## Break it on purpose

| Break | What students see |
| --- | --- |
| Remove the `ANTHROPIC_API_KEY` secret | `ai-eval-gate` fails with an authentication error: why secrets must be set per repository |
| Remove `if: always()` from an upload step | No reports when tests fail, exactly when you need them |
| Commit a `.env` file with a fake key | Discuss: GitHub secret scanning, key rotation, `.gitignore` |

## Student exercises

1. Add a job that runs the Phase 3 Playwright suite on Firefox and WebKit as well (`pytest -m smoke --browser firefox --browser webkit`).
2. Add a status badge to your repository README.
3. Make the eval gate run only when files in `Phase-7-AI-Evals/prompts/` change (`paths:` filter).
