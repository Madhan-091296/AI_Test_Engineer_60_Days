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
