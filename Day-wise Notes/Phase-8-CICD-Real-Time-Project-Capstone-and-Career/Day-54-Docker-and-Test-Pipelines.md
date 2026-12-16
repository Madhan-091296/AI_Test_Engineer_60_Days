# Day 54: Docker and Test Pipelines

AI Test Engineer Course · Phase 8: CI/CD, Real-Time Project, Capstone and Career

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

"It works on my machine" is the most expensive sentence in testing. Today you package the real-time project's tests with **Docker**, so they run the same on every computer and CI runner; start the app and the tests in separate containers with **Docker Compose**; and design a complete test pipeline: which tests run when, how long they may take, what happens with flaky tests, and where the evidence goes. You also meet Kubernetes and cloud test environments.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 50 min | Images and containers, the Playwright image, a Dockerfile for ShopEasy's tests, Docker Compose, pipeline design, flaky tests in CI, Kubernetes and cloud |
| Hands-on lab | 100 min | Build and run the test image; app and tests in two containers; design ShopEasy's pipeline; a "bug hunt" job |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Explain images, containers and why tests run in them.
2. Build and run a test image based on the official Playwright image.
3. Run an application and its tests in separate containers with Docker Compose.
4. Design a test pipeline: stages, triggers, time limits, flaky-test policy, evidence.
5. Explain where Kubernetes and cloud environments meet testing.

**Before you start.** Day 53 done. Docker Desktop installed (https://www.docker.com/products/docker-desktop/).

## At work: where today's skill is used

> 🏢 **At work.** A team's visual tests passed on every laptop and failed on the CI server: different fonts. Another team's tests failed only on Mondays: the CI machine had been updated over the weekend. Both problems disappeared when the tests ran in the same Docker image everywhere, with the Playwright version pinned.

## 1. Images and containers

> 💡 **In plain words:** a Docker container is a lunch box packed at home: everything the app needs is inside, so it tastes the same whether you open it at the office, at school or on the train (any computer).

- An **image** is a packed, read-only box: an operating system, Python, browsers, your code. Built from a **Dockerfile**.
- A **container** is a running copy of an image. Start it, run the tests, throw it away.
- **Microsoft publishes Playwright images** with Python and all browsers already installed: `mcr.microsoft.com/playwright/python:v1.66.0-noble`. Use the tag that matches the Playwright version in `requirements.txt`, or the browsers and the library will not match.

## 2. A test image for ShopEasy

[Real-Time-Project/docker/Dockerfile](../../Real-Time-Project/docker/Dockerfile):

```dockerfile
# One image with Python, the Playwright browsers, ShopEasy and the test framework (Day 54).
# Build from the Real-Time-Project folder:
#   docker build -f docker/Dockerfile -t shopeasy-tests .
#   docker run --rm shopeasy-tests                                   # smoke tests
#   docker run --rm shopeasy-tests pytest -n 4 -m "not visual"       # any other command
#   docker run --rm -v "$PWD/reports:/work/shopeasy-playwright-framework/reports" shopeasy-tests \
#          pytest -m smoke --html=reports/report.html --self-contained-html   # keep the report on your computer
# Keep the image tag equal to the Playwright version in requirements.txt (here 1.66.0).
FROM mcr.microsoft.com/playwright/python:v1.66.0-noble
WORKDIR /work
COPY shopeasy-playwright-framework/requirements.txt shopeasy-playwright-framework/requirements.txt
RUN pip install --no-cache-dir -r shopeasy-playwright-framework/requirements.txt
COPY shopeasy-app shopeasy-app
COPY shopeasy-playwright-framework shopeasy-playwright-framework
WORKDIR /work/shopeasy-playwright-framework
# the framework starts ShopEasy itself (TEST_ENV=local), so one container is enough
CMD ["pytest", "-m", "smoke", "-n", "4"]
```

Line by line: start from the Playwright image; install the Python packages first (Docker caches this layer, so rebuilding after a code change is fast); copy the app and the framework; run the smoke tests by default. Because the framework starts ShopEasy itself, one container is enough. A `.dockerignore` file keeps `.venv`, caches and reports out of the image.

## 3. The app and the tests in separate containers

In real projects the application runs in its own container (or a test environment) and the tests call it over the network. [Real-Time-Project/docker/compose.yaml](../../Real-Time-Project/docker/compose.yaml):

```yaml
# Day 54: the app and the tests in separate containers, like a real test environment.
#   docker compose -f docker/compose.yaml up --build --abort-on-container-exit
services:
  shopeasy:
    build:
      context: ..
      dockerfile: docker/Dockerfile
    working_dir: /work/shopeasy-app
    command: ["python", "-m", "shopeasy_app", "--reset", "--port", "8000"]
    environment:
      SHOPEASY_HOST: 0.0.0.0                   # listen to other containers, not only to itself
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')"]
      interval: 2s
      retries: 15
  tests:
    build:
      context: ..
      dockerfile: docker/Dockerfile
    depends_on:
      shopeasy:
        condition: service_healthy
    environment:
      TEST_ENV: dev
      BASE_URL: http://shopeasy:8000           # the app's container name is its address
    command: ["pytest", "-m", "smoke and not visual", "-p", "no:xdist"]
```

- The tests reach the app at `http://shopeasy:8000`: in Compose, a service's name is its address.
- `SHOPEASY_HOST: 0.0.0.0` makes the app accept connections from other containers.
- The health check makes the tests wait until the app answers.
- The tests use `TEST_ENV=dev` with `BASE_URL`, so the framework does not start its own app: the same switch you use to test a shared QA environment (Day 31). This mode was checked without Docker: with `TEST_ENV=dev` and `BASE_URL` pointing at a running ShopEasy, the smoke tests passed.

## 4. Designing a test pipeline

| Stage | Trigger | Tests | Time budget |
| --- | --- | --- | --- |
| Fast checks | Every push | Developer unit tests, lint | 1-2 minutes |
| Smoke | Every pull request | `-m smoke`, one browser | under 5 minutes |
| Regression | Every night, before a release | Everything, three browsers, in parallel | under 30 minutes |
| Bug hunt | Every night | `--bugs-mode`: the suite must **fail** | a few minutes |
| AI eval gate | Before a release | Phase 7 evals (they cost money) | depends |

Rules that keep a pipeline trusted:

- **Fast feedback first**: the quickest, most important tests run first; slow ones run later or at night.
- **Evidence always**: reports, JUnit, traces and screenshots uploaded even (especially) when tests fail.
- **Flaky tests**: never "just re-run until green". Quarantine a flaky test with a marker and a ticket, keep running it separately, fix the root cause (Day 26). Reruns (`--reruns 1`) only if the team agrees, with a list of what needed them.
- **Pinned versions**: Python, Playwright and the Docker image tag.
- **The pipeline must be able to fail**: the bug-hunt job runs the suite against ShopEasy's bugs mode and expects failures. If it ever passes, the tests have stopped testing.

## 5. Kubernetes and cloud environments

**Kubernetes (K8s)** runs and scales containers across many machines: pods (running containers), deployments (keep N copies running), services (stable network addresses). Testers meet it when test environments are created per branch ("preview environments") or when large test suites run in parallel pods. Useful commands to recognise: `kubectl get pods`, `kubectl logs <pod>`.

**Cloud test environments (AWS, Azure, GCP):** test environments created on demand from code (infrastructure as code), device and browser clouds (Day 38), managed databases for test data, and cloud-hosted CI runners. Know the names: AWS (EC2, S3, CodeBuild, Device Farm), Azure (DevOps Pipelines, Playwright Testing), GCP (Cloud Build, Firebase Test Lab).

## 6. Hands-on lab (100 min)

> These Docker steps were written but not run on the machine where this course was built (Docker was not installed there). Run them once before teaching.

1. **Build and run (25 min).** From the `Real-Time-Project` folder:

```bash
docker build -f docker/Dockerfile -t shopeasy-tests .
docker run --rm shopeasy-tests
docker run --rm -v "$PWD/reports:/work/shopeasy-playwright-framework/reports" shopeasy-tests \
       pytest -m smoke --html=reports/report.html --self-contained-html
```

   Open the report from the `reports` folder on your computer.

2. **Two containers (25 min).** `docker compose -f docker/compose.yaml up --build --abort-on-container-exit`. Read both containers' logs: which one started first, and why?
3. **Pipeline design (30 min).** Write ShopEasy's pipeline as a table (section 4) for your team: which stages, which markers, which browsers, which time budgets, who is told when it fails.
4. **The bug-hunt job (20 min).** Add a job to your workflow that runs `pytest --bugs-mode -n 4 -m "not visual"` and **passes only if pytest fails** (`! pytest ...` in a bash step). Explain to your team why a test suite needs a test.

## 7. Assignment (due before Day 55)

1. Change the GitHub Actions smoke job to run inside the Playwright image (`container: mcr.microsoft.com/playwright/python:v1.66.0-noble`) and remove the browser install step.
2. Write a one-page flaky-test policy for your team.
3. List three things that could make the Docker image and the GitHub runner behave differently.

## 8. Quiz

<details><summary>1. What is the difference between an image and a container?</summary>

An image is a packed, read-only template built from a Dockerfile; a container is a running copy of it.

</details>

<details><summary>2. Why must the Playwright image tag match the Playwright version in requirements.txt?</summary>

Each Playwright version needs its own browser builds; a different version cannot find or drive the browsers in the image.

</details>

<details><summary>3. How do the tests reach the app in Docker Compose?</summary>

By the app's service name as the host name, here `http://shopeasy:8000`.

</details>

<details><summary>4. Why install requirements before copying the code in a Dockerfile?</summary>

Docker caches each step; the slow install step is reused until `requirements.txt` changes, so rebuilding after a code change is fast.

</details>

<details><summary>5. What is the bug-hunt job for?</summary>

It runs the suite against the app with deliberate bugs and must fail. If it ever passes, the tests have stopped catching bugs.

</details>



## 9. Interview questions with model answers

<details><summary>1. Why use Docker for testing?</summary>

Reproducible environments: the same versions of Python, Playwright, browsers, fonts and libraries locally and in CI; easy to start dependencies such as the application under test or a database next to the tests (Docker Compose); and isolated, disposable test environments that leave nothing behind.

</details>

<details><summary>2. How would you design the test pipeline for a web shop?</summary>

Fast checks on every push; smoke tests on every pull request in one browser, under five minutes; the full regression in three browsers in parallel every night and before releases; evidence always uploaded; flaky tests quarantined with a ticket, not re-run until green; versions pinned and tests run in the same container everywhere; and a job proving the suite still fails on a known-bad build.

</details>

## 10. Recap

1. Images are packed environments; containers are running copies; tests run the same everywhere.
2. Use the official Playwright image with the matching tag.
3. Compose runs the app and the tests in separate containers; the service name is the address.
4. A pipeline: fast checks, smoke, nightly regression, a bug-hunt job, an eval gate; evidence always.
5. Flaky tests are quarantined and fixed, never hidden by re-runs.
