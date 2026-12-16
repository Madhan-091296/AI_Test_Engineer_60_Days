# Test-runner image for the Phase 4 Playwright framework (Day 42).
# Build from the "Phase-wise Demos" folder:
#   docker build -f Phase-8-CICD-and-Capstone/docker/Dockerfile -t saucedemo-tests .
#   docker run --rm saucedemo-tests                       # smoke tests
#   docker run --rm saucedemo-tests pytest -m regression  # any other command
# Keep the image tag's version equal to the Playwright version pip installs.
FROM mcr.microsoft.com/playwright/python:v1.66.0-noble
WORKDIR /tests
COPY Phase-4-Playwright-Framework/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY Phase-4-Playwright-Framework/ .
CMD ["pytest", "-m", "smoke"]
