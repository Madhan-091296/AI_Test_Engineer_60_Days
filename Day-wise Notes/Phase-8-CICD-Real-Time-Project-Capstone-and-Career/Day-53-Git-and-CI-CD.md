# Day 53: Git and CI/CD

AI Test Engineer Course · Phase 8: CI/CD, Real-Time Project, Capstone and Career

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Tests that only run on your laptop protect nobody. Today you put the real-time project under Git, learn the branch and pull-request workflow every team uses, and make a CI pipeline run ShopEasy's developer tests and smoke tests on every change, with reports and traces kept as artifacts. You also see the same pipeline in Jenkins.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 50 min | Git essentials, branches and pull requests, CI/CD, GitHub Actions, secrets, artifacts, Jenkins |
| Hands-on lab | 100 min | The real-time project on GitHub; the ShopEasy pipeline; a pull request that turns red, then green |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Use Git daily: clone, branch, commit, push, pull request, merge.
2. Explain CI and CD and where tests and evals fit in a pipeline.
3. Write a GitHub Actions workflow that installs, tests and keeps reports.
4. Use secrets and artifacts safely.
5. Read the same pipeline in Jenkins.

**Before you start.** Day 52 done. A GitHub account and Git installed (`git --version`).

## At work: where today's skill is used

> 🏢 **At work.** A developer changes the coupon code on a Friday afternoon. Within six minutes the pull request shows a red cross: the FIRST10 tests failed, with a screenshot and a trace attached. The bug never reaches customers, and nobody had to remember to run anything. That pipeline is what you build today.

## 1. Git essentials

> 💡 **In plain words:** Git is a time machine plus a shared notebook for code: every saved change (a **commit**) can be seen and undone, and a **branch** lets you try something without disturbing everyone else's copy.

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"

git init                          # start tracking a folder
git status                        # what changed
git add tests/test_login.py       # stage a file (or: git add .)
git commit -m "Add login data-driven tests"
git remote add origin https://github.com/<you>/shopeasy-tests.git
git push -u origin main

git switch -c feature/checkout-tests    # new branch
# ...work, add, commit...
git push -u origin feature/checkout-tests
# open a pull request on GitHub; after review, merge it

git switch main && git pull       # get the latest main
```

**`.gitignore`** keeps junk and secrets out:

```
.venv/
__pycache__/
reports/
test-results/
auth/
.env
*.log
```

**Workflow most teams use:** a short-lived branch per change → pull request → automatic tests run → code review → merge to `main`. Never commit secrets: if one is committed, rotate (replace) it immediately, because Git history keeps it.

## 2. CI/CD

![CI/CD pipeline](../images/d42-ci.svg)

> 💡 **In plain words:** CI is a quality gate at a factory: every new part is inspected automatically the moment it is made, not at the end of the year. CD then ships the approved parts to customers automatically.

- **Continuous integration (CI):** every change is merged often and automatically built and tested.
- **Continuous delivery / deployment (CD):** every change that passes is automatically ready to release (delivery) or released (deployment).

Where tests run:

```
Commit / PR ──> lint + unit tests ──> API tests ──> UI smoke ──> AI smoke eval ──> merge
Nightly      ──> full UI regression ──> full eval suite ──> report to the team
Before release ──> full regression + full evals + performance check ──> deploy
```

Fast tests on every change, slow and expensive tests on a schedule. A failing test **blocks** the merge or release: that is the whole point.

## 3. GitHub Actions

Workflows are YAML files in `.github/workflows/`. Key words:

| Term | Meaning |
| --- | --- |
| `on` | Triggers: push, pull_request, schedule (cron), workflow_dispatch (manual button) |
| `jobs` | Groups of steps; run in parallel unless `needs:` links them |
| `runs-on` | The machine: `ubuntu-latest`, `windows-latest`, `macos-latest` |
| `steps` | `uses:` a ready-made action, or `run:` a shell command |
| `secrets` | Encrypted values set in repository settings, read as `${{ secrets.NAME }}` |
| `artifacts` | Files kept after the run: reports, screenshots, traces |

### ShopEasy's pipeline

The real-time project's workflow, [Real-Time-Project/ci/github-actions.yml](../../Real-Time-Project/ci/github-actions.yml): developer unit tests and smoke tests on every push and pull request; the full suite in Chromium, Firefox and WebKit every night.

```yaml
# Copy to .github/workflows/shopeasy-tests.yml at the root of your repository.
# Smoke tests on every push and pull request; the full suite in three browsers every night.
name: ShopEasy tests

on:
  push:
  pull_request:
  schedule:
    - cron: "30 20 * * *"            # 02:00 IST every night
  workflow_dispatch:

jobs:
  smoke:
    if: github.event_name != 'schedule'
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: Real-Time-Project/shopeasy-playwright-framework
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r requirements.txt
      - run: python -m playwright install --with-deps chromium
      - name: Developer unit tests
        working-directory: Real-Time-Project/shopeasy-app
        run: pytest -q
      - name: Smoke tests
        run: pytest -m smoke -n 4 --junitxml=reports/junit.xml --html=reports/report.html --self-contained-html
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: smoke-reports
          path: |
            Real-Time-Project/shopeasy-playwright-framework/reports/
            Real-Time-Project/shopeasy-playwright-framework/test-results/

  regression:
    if: github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        browser: [chromium, firefox, webkit]
    defaults:
      run:
        working-directory: Real-Time-Project/shopeasy-playwright-framework
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r requirements.txt
      - run: python -m playwright install --with-deps ${{ matrix.browser }}
      - name: Full suite (visual tests run only where their baselines were made)
        run: >
          pytest -n 4 -m "not visual" --browser ${{ matrix.browser }}
          --junitxml=reports/junit-${{ matrix.browser }}.xml --alluredir=reports/allure
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: regression-${{ matrix.browser }}
          path: |
            Real-Time-Project/shopeasy-playwright-framework/reports/
            Real-Time-Project/shopeasy-playwright-framework/test-results/
```

Points to notice: `cache: pip` (faster installs), `--with-deps` (the browsers' system libraries on Linux), `if: always()` on uploads (keep evidence especially when tests fail), the `matrix` (one job per browser, in parallel), and `fail-fast: false` (one browser failing does not cancel the others).

## 4. Jenkins in brief

Many companies use Jenkins. The same ideas as a `Jenkinsfile` (the "AI evals" stage runs your Day 51 eval suite, with the API key from Jenkins' credential store):

```groovy
pipeline {
  agent any
  triggers { cron('H 1 * * *') }
  environment { HEADLESS = '1' }
  stages {
    stage('Install') { steps { sh 'pip install -r requirements.txt' } }
    stage('UI tests') { steps { sh 'pytest -m "smoke or regression" --junitxml=reports/junit.xml' } }
    stage('AI evals') {
      steps {
        withCredentials([string(credentialsId: 'anthropic-key', variable: 'ANTHROPIC_API_KEY')]) {
          sh 'pytest -m eval --junitxml=reports/eval-junit.xml'
        }
      }
    }
  }
  post {
    always {
      junit 'reports/*.xml'
      archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
    }
  }
}
```

## 5. Hands-on lab (100 min)

1. **Repository (20 min).** Create a GitHub repository and push the `Real-Time-Project` folder (with `.gitignore`; never `.env`, `.venv` or reports). Read the [sprint guide](../../Real-Time-Project/docs/sprint-guide.md)'s Git workflow.
2. **Pipeline (25 min).** Copy `Real-Time-Project/ci/github-actions.yml` to `.github/workflows/shopeasy-tests.yml` at the root of your repository. Push and watch the **Actions** tab. Fix any failures (common ones: a missing package in `requirements.txt`, a test that depends on a file on your laptop).
3. **Artifacts (10 min).** Download the smoke-report artifact and open the HTML report.
4. **A red pull request (25 min).** Make a branch, break a test on purpose (expect `Rs 7,949.00` in the first-purchase journey), open a pull request and see the red check. Download the trace from the artifact and find the cause. Fix it and watch it turn green.
5. **Branch protection (10 min).** Require the smoke check before merging into `main`.
6. **Nightly (10 min).** Run the regression job by hand ("Run workflow"): three browsers, in parallel.

The pipeline has not been run in GitHub Actions while this course was written: run it once in your own repository before teaching.

## 6. Assignment (due before Day 54)

1. Add a status badge for the workflow to your repository's README.
2. Add a job that runs the API tests only (`pytest -m api -n 4`) in parallel with the smoke job.
3. Write the Jenkinsfile for the same smoke and regression stages.

## 7. Quiz

<details><summary>1. What is the difference between CI and CD?</summary>

CI automatically builds and tests every change merged often; CD makes every passing change ready to release (delivery) or releases it automatically (deployment).

</details>

<details><summary>2. Why upload reports with `if: always()`?</summary>

So reports and screenshots are kept even when tests fail, which is exactly when you need them.

</details>

<details><summary>3. What does a cron expression `30 1 * * *` mean?</summary>

Every day at 01:30 (UTC on GitHub Actions).

</details>

<details><summary>4. Why do the regression jobs use `fail-fast: false`?</summary>

So one browser failing does not cancel the other browsers' jobs: you see every browser's result in one run.

</details>

<details><summary>5. You committed a password and pushed it. Is deleting it in the next commit enough?</summary>

No. Git history still contains it. Replace (rotate) the password immediately, then remove it from the code; cleaning history is optional, rotation is not.

</details>

<details><summary>6. Which tests belong on every pull request, and which on a schedule?</summary>

Fast, stable ones on every change (unit tests, API tests, UI smoke, a small AI smoke eval); slow or expensive ones nightly or before a release (full UI regression in all browsers, full eval suite, performance).

</details>

## 8. Interview questions with model answers

<details><summary>1. How do you handle secrets in pipelines?</summary>

Encrypted CI secrets injected as environment variables, least-privilege keys per environment, nothing in code or logs, rotation if exposed, and no secrets for untrusted fork builds.

</details>

<details><summary>2. Describe the CI pipeline for your test project.</summary>

On every push and pull request: install from a pinned `requirements.txt`, run the developer unit tests, then the Playwright smoke tests in parallel, with JUnit and HTML reports and traces uploaded as artifacts even when tests fail; the check is required before merging. Every night, the full suite runs in Chromium, Firefox and WebKit in parallel jobs. Evals that cost money run on a schedule with the API key from the secret store.

</details>

<details><summary>3. A test passes locally but fails only in CI. What do you check?</summary>

The CI artifacts first (trace, screenshot, log). Then the differences: headless mode and screen size, a slower machine, missing system libraries or browsers, environment variables and secrets, files that exist only on my laptop, test data shared by parallel jobs, and different package or browser versions (pin them, or use the same Docker image, Day 54).

</details>

<details><summary>4. What is branch protection, and why does QA care?</summary>

A repository rule that blocks merging into `main` until required checks (such as the smoke tests) pass and a review is approved. It makes the test suite a real gate instead of an optional report.

</details>

## 9. Recap

1. Git: branch, commit, push, pull request, review, merge; never commit secrets or generated files.
2. CI runs the tests on every change; CD delivers what passes.
3. GitHub Actions: install, test, keep reports and traces with `if: always()`.
4. Secrets in the CI secret store; a matrix for browsers; schedules for nightly runs.
5. Jenkins does the same with stages in a Jenkinsfile.
