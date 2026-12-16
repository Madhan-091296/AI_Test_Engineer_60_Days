# Module 3: Load Testing with Locust, JMeter and k6

AI Test Engineer Course · Industry Skills Modules · Take after Day 40

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Day 40 explained load, stress, spike and soak tests, and why percentiles matter. Today you **run** them. You write a realistic load test for ShopEasy in Locust (Python), make it pass or fail against agreed targets so it can gate a pipeline, find a real bottleneck in the results, and then build the same test in JMeter and k6, the two tools job postings name most often.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 40 min | Workload models, virtual users, think time, test data, thresholds, reading results |
| Lab A: Locust | 70 min | Load test, stress test, spike test, thresholds and exit codes, finding the bottleneck |
| Lab B: JMeter and k6 | 50 min | The same test as a JMeter plan (non-GUI run, HTML report) and as a k6 script |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Design a workload model: which requests, in which mix, with how many users and how much think time.
2. Write a Locust test with weighted tasks, per-user log-in, grouped URLs and business checks.
3. Turn an SLA into thresholds that fail the run (exit code 1), for CI.
4. Run load, stress and spike shapes, and read percentiles to find the bottleneck.
5. Build and run the same test in JMeter (thread groups, samplers, extractors, assertions, non-GUI mode) and k6 (scenarios, checks, thresholds).
6. Explain the rules that keep load testing safe and its results honest.

**Before you start.** Day 40 done. `pip install locust`. For Lab B: [JMeter](https://jmeter.apache.org/download_jmeter.cgi) (needs Java 8 or later; Java 17 or 21 recommended) and [k6](https://grafana.com/docs/k6/latest/set-up/install-k6/).

> ⚠️ **Only load test systems you own or have written permission to test.** Today you test the ShopEasy that **you** start on your own machine. A load test against someone else's site is indistinguishable from an attack.

## At work: where today's skill is used

> 🏢 **At work.** A food-delivery company plans a cricket-final promotion. Two weeks before, the performance tester runs the expected peak (8,000 users, mostly browsing menus, 1 in 10 ordering) against a production-sized test environment. P95 for "place order" is 4 seconds: the payment service opens a new database connection per request. After the fix, the same test shows 450 ms. The test runs every night afterwards, and a pull request that pushes P95 over 800 ms fails the pipeline.

## 1. Designing a load test: the workload model

> 💡 **In plain words:** a load test is a rehearsal. A rehearsal is only useful if the "audience" behaves like the real one: most people look around, some put things in a basket, few buy, and everyone pauses between clicks.

Before writing code, answer five questions (ask the product owner or read the analytics):

| Question | ShopEasy's answer (for this lab) |
| --- | --- |
| Which journeys? | browse, search, view a product, add to cart, check out |
| In which mix? | browse 6 : search 3 : view 3 : add to cart 2 : check out 1 |
| How many users at peak? | 20 for the load test; 100 to stress it |
| How long do users pause? | 1 to 3 seconds between actions (**think time**) |
| What are the targets (SLA)? | under 1% errors; P95 under 800 ms; checkout P95 under 1,500 ms |

Words you need:

- **Virtual user (VU)**: a simulated person running a script in a loop. 20 VUs with 2 seconds of think time is very different from 20 requests per second.
- **Ramp-up**: starting users gradually (5 per second) instead of all at once, so you can see where it starts to hurt.
- **Throughput**: requests per second the system handled.
- **Correlation**: taking a value from one response (a token, an order number) and using it in the next request. Every real load test needs it.
- **Test data**: each VU needs its own account and enough stock. Shared accounts make carts collide and give false errors.

## 2. Locust: load tests in Python

> 💡 **In plain words:** in Locust, a class describes one kind of user, and each `@task` is something that user does. The number in `@task(6)` is how often, compared with the other tasks.

The lab's [locustfile.py](../../Real-Time-Project/industry-labs/m3-load-testing/locustfile.py), shortened:

```python
from locust import HttpUser, between, events, task


class Shopper(HttpUser):
    wait_time = between(1, 3)                       # think time between tasks

    def on_start(self):                             # once per virtual user: its own account
        email = f"load.{uuid.uuid4().hex[:10]}@shopeasy.test"
        self.client.post("/api/auth/register", json={"name": "Load Tester", "email": email, "password": "Passw0rd!"})
        token = self.client.post("/api/auth/login", json={"email": email, "password": "Passw0rd!"}).json()["token"]
        self.client.headers["Authorization"] = f"Bearer {token}"     # correlation: reuse the token

    @task(6)
    def browse(self):
        self.client.get("/api/products", params={"page": random.choice([1, 2])}, name="/api/products")

    @task(3)
    def view_product(self):
        # name= groups /api/products/1, /2, /3 ... into ONE line of the report
        self.client.get(f"/api/products/{random.choice(PRODUCT_IDS)}", name="/api/products/[id]")

    @task(1)
    def checkout(self):
        with self.client.post("/api/orders", json=ADDRESS, name="/api/orders", catch_response=True) as response:
            if response.status_code != 201:
                response.failure(f"order refused: {response.status_code}")
            elif not response.json().get("number", "").startswith("SE-"):
                response.failure("order has no SE- number")      # a 201 can still be wrong
```

Three details make it realistic:

1. **Test data prepared before the run.** A `test_start` listener logs in as admin and creates a "Load Test Item" with a stock of 1,000,000, so thousands of orders never run out of stock. Real teams prepare data the same way (an admin API or a seed script), never by using up the real catalogue.
2. **Business checks** with `catch_response`: status codes alone miss "200 OK, but the order has no number".
3. **The SLA in code.** A `quitting` listener compares the results with the targets and sets the exit code:

```python
THRESHOLDS = {"max_fail_ratio": 0.01, "p95_ms": 800, "checkout_p95_ms": 1500}

@events.quitting.add_listener
def check_thresholds(environment, **kwargs):
    stats = environment.stats
    problems = []
    if stats.total.fail_ratio > THRESHOLDS["max_fail_ratio"]:
        problems.append(f"fail ratio {stats.total.fail_ratio:.2%}")
    p95 = stats.total.get_response_time_percentile(0.95)
    if p95 > THRESHOLDS["p95_ms"]:
        problems.append(f"overall p95 {p95:.0f} ms > {THRESHOLDS['p95_ms']} ms")
    # ... checkout's own target
    environment.process_exit_code = 1 if problems else 0     # 1 fails the CI job
```

## 3. Hands-on lab A: Locust (70 min)

### Step 1: start ShopEasy and Locust's web UI (10 min)

```bash
cd Real-Time-Project/shopeasy-app
python -m shopeasy_app --reset                   # terminal 1: leave it running

cd Real-Time-Project/industry-labs/m3-load-testing
pip install -r requirements.txt
locust -f locustfile.py --host http://127.0.0.1:8000     # terminal 2
```

Open http://localhost:8089, start 20 users at 5 per second, and watch the **Charts** tab for a minute: users, requests per second, and response times rising and settling. Then stop the test.

### Step 2: a headless load test with a verdict (15 min)

This is how it runs in CI: no browser, a fixed duration, CSV and HTML results, and an exit code.

```bash
locust -f locustfile.py --host http://127.0.0.1:8000 --headless -u 20 -r 5 -t 30s --csv results/run --html results/report.html --only-summary
```

What we got (your numbers will differ a little):

```
Type     Name                          # reqs      # fails |    Avg     Min     Max    Med
POST     /api/auth/login                   20     0(0.00%) |    476     400     622    470
POST     /api/auth/register                20     0(0.00%) |    574     466     670    580
GET      /api/cart                         25     0(0.00%) |      6       4      10      7
POST     /api/cart/items                   32     0(0.00%) |     25      13     118     21
POST     /api/orders                       12     0(0.00%) |     31      11      63     25
GET      /api/products                     95     0(0.00%) |    318     304     478    320
GET      /api/products/[id]                50     0(0.00%) |      8       3      72      6
GET      /api/products?q=[text]            52     0(0.00%) |    317     306     372    320
         Aggregated                       306     0(0.00%) |    227       3     670    310

THRESHOLDS MET: fail ratio 0.00%, p95 560 ms
```

Read it like a performance tester:

- **`/api/products` never goes below about 300 ms**, even with few users. Something adds a fixed delay. (It is deliberate: ShopEasy's `SHOPEASY_LATENCY_MS` setting simulates a slow product service. Try `SHOPEASY_LATENCY_MS=0` and compare.)
- **Register and login take about 500 ms**, far slower than everything else. Why would logging in be slow? Keep that question for Step 3.
- **The orders call is fast** (25 ms median): checkout is not today's problem.

`echo $?` (PowerShell: `$LASTEXITCODE`) prints `0`: the run met its targets.

### Step 3: stress it and find the bottleneck (20 min)

Five times the users:

```bash
locust -f locustfile.py --host http://127.0.0.1:8000 --headless -u 100 -r 25 -t 30s --only-summary
```

```
POST     /api/auth/login            100     0(0.00%) |   3349     351   10051   3400
POST     /api/auth/register         100     0(0.00%) |   4473     867   12640   4200
POST     /api/orders                 52     0(0.00%) |    226      12    3228     20
         Aggregated                1197     0(0.00%) |    936       3   12640    310

Response time percentiles     50%    90%    95%    99%
POST     /api/auth/login       3400   4800   6700  10000
POST     /api/auth/register    4200   8500  10000  12640

THRESHOLDS MISSED: overall p95 4500 ms > 800 ms
```

The exit code is now `1`: in CI this run would stop the release.

**Finding the bottleneck.** No request failed, but log-ins went from 0.5 to 3.4 seconds (median) and 10 seconds at P99, while browsing stayed near 310 ms. Only log-in and register slowed down, so the cause is in what they share. Open `shopeasy-app/shopeasy_app/db.py`:

```python
def hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()
```

Password hashing runs 100,000 rounds **on purpose**, so stolen hashes are slow to crack. It costs CPU time, and 100 users logging in together queue for the CPU. That is a real finding to report, not a bug to "fix" by weakening security. Typical recommendations: more CPU or more app instances for the login service, keep sessions longer so users log in less often, and a separate SLA for log-in.

> 💡 **In plain words:** a bottleneck is the narrowest part of the bottle. Pouring faster does not help; you find the neck by seeing which requests slow down first while others stay fast.

### Step 4: a spike (15 min)

[spike_shape.py](../../Real-Time-Project/industry-labs/m3-load-testing/spike_shape.py) holds 5 users for 20 seconds, jumps to 40 (a sale starts), then drops back to 5:

```python
class SpikeShape(LoadTestShape):
    stages = [(20, 5, 5), (40, 40, 20), (60, 5, 20)]      # (until second, users, spawn rate)

    def tick(self):
        run_time = self.get_run_time()
        for until, users, rate in self.stages:
            if run_time < until:
                return users, rate
        return None                                          # stop
```

```bash
locust -f locustfile.py,spike_shape.py --host http://127.0.0.1:8000 --headless --only-summary
```

We saw register and log-in reach about 2 seconds at P95 during the jump, and `THRESHOLDS MISSED: overall p95 1300 ms > 800 ms`. The 35 new users all logged in at the same moment: the same bottleneck, triggered by a spike instead of steady load. Note what happened **after** the spike: did response times come back down? Recovery is part of the result.

### Step 5: rules that keep results honest (10 min, discussion)

1. **Think time**: without it, 20 VUs act like 200 people and the results mean nothing.
2. **One account per VU** and data prepared before the run.
3. **Warm up**: ignore the first minute of a long test (caches, connection pools).
4. **Watch the load generator**: if your laptop's CPU is at 100%, you are measuring your laptop. For big tests use distributed mode (`locust --master` and `--worker`) or several machines.
5. **Production-like environment**: same size database, same configuration. ShopEasy on a laptop is for learning the method, not for real capacity numbers.
6. **Report percentiles, errors and throughput together**, with the user count and duration. "Average 227 ms" alone hides the 670 ms users.

## 4. JMeter: the same test as a test plan

> 💡 **In plain words:** JMeter builds the same rehearsal from boxes in a tree instead of code: a box for the group of users, a box for each request, and small boxes under a request to pull out a token or check the answer.

JMeter is the most common load tool in job postings, especially in services companies and banks. Its test plans are XML files (`.jmx`) that you build in the GUI and run without the GUI.

| JMeter element | Locust equivalent | In [shopeasy-load.jmx](../../Real-Time-Project/industry-labs/m3-load-testing/jmeter/shopeasy-load.jmx) |
| --- | --- | --- |
| **Test Plan** | the locustfile | "ShopEasy load test (Module 3)" |
| **setUp Thread Group** | `test_start` listener | logs in as admin, creates the load-test product |
| **Thread Group** (threads, ramp-up, loops) | `-u`, `-r`, `-t` | "Shoppers": `${__P(users,10)}` threads, 3 loops |
| **HTTP Request Defaults** | `--host` | host and port from `-Jhost` / `-Jport` |
| **HTTP Header Manager** | `self.client.headers` | `Content-Type`, `Authorization: Bearer ${token}` |
| **HTTP Request** sampler | `self.client.get/post` | one per call; names group URLs (`GET /api/products/[id]`) |
| **Once Only Controller** | `on_start` | register and log in once per thread |
| **JSON Extractor** | `.json()["token"]` | saves `token`, `admin_token`, `product_id` (correlation) |
| **Response Assertion** / **JSON Assertion** | `catch_response` | status 201; `$.number` matches `SE-\d+` |
| **Uniform Random Timer** | `wait_time = between(1, 3)` | 1 to 3 s think time |
| Functions `${__P()}`, `${__Random()}`, `${__RandomString()}` | Python code | settings from the command line, random ids, unique emails |
| `props.put(...)` in a JSR223 PostProcessor | a module variable | shares `product_id` from the setUp group with every thread |

### Hands-on lab B1: run the JMeter plan (25 min)

1. Open the plan in the GUI to **read** it: `jmeter` (or `jmeter.bat`), then File → Open → `jmeter/shopeasy-load.jmx`. Expand the tree and match each element to the table above.
2. **Run it without the GUI.** The GUI is for building and debugging only; it uses too much memory for real load:

```bash
cd Real-Time-Project/industry-labs/m3-load-testing
jmeter -n -t jmeter/shopeasy-load.jmx -Jport=8000 -Jusers=10 -Jloops=3 -l results/jmeter.jtl -e -o results/jmeter-report
```

| Option | Meaning |
| --- | --- |
| `-n` | non-GUI mode |
| `-t` | the test plan |
| `-Jname=value` | a property, read in the plan with `${__P(name,default)}` |
| `-l` | the results file (one line per request) |
| `-e -o folder` | build the HTML dashboard into an empty folder |

What we got:

```
summary =    142 in 00:00:14 =   10.2/s Avg:    94 Min:     3 Max:   323 Err:     0 (0.00%)
```

142 is exactly right: 2 set-up requests, plus 10 users × (register + log in + 3 loops × 4 requests). Counting requests is a quick sanity check that the plan did what you meant.

3. Open `results/jmeter-report/index.html`: the **Statistics** table gives percentiles per request, and **Response Times Over Time** shows how they changed as users ramped up.

### Hands-on lab B2: k6 (25 min)

k6 scripts are JavaScript; thresholds are part of the script, and a failed threshold gives exit code 99. Read [k6/shopeasy-load.js](../../Real-Time-Project/industry-labs/m3-load-testing/k6/shopeasy-load.js):

```javascript
export const options = {
  scenarios: {
    shoppers: { executor: 'ramping-vus', startVUs: 0,
      stages: [ { duration: '10s', target: 20 }, { duration: '20s', target: 20 }, { duration: '5s', target: 0 } ] },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<800'],
    'http_req_duration{name:place_order}': ['p(95)<1500'],
    checks: ['rate>0.99'],
  },
};

export function setup() { /* admin creates the load-test product; returns { productId } */ }

export default function (data) {             // one iteration of one virtual user
  // register and log in on the first iteration, then browse, view, and sometimes buy
  const order = http.post(`${BASE}/api/orders`, body, { ...auth, tags: { name: 'place_order' } });
  check(order, { 'order is 201': (r) => r.status === 201 });
}
```

```bash
k6 run -e BASE_URL=http://127.0.0.1:8000 k6/shopeasy-load.js
```

What we got (shortened):

```
  █ THRESHOLDS
    checks             ✓ 'rate>0.99' rate=100.00%
    http_req_duration  ✓ 'p(95)<800' p(95)=317.41ms
      {name:place_order} ✓ 'p(95)<1500' p(95)=29.16ms
    http_req_failed    ✓ 'rate<0.01' rate=0.00%
```

Change `'p(95)<800'` to `'p(95)<100'` and run again: k6 marks the threshold ✗ and exits with code 99.

### Which tool when?

| | Locust | JMeter | k6 |
| --- | --- | --- | --- |
| Scripts in | Python | GUI (XML files) | JavaScript |
| Best for | teams already writing Python tests (like this course) | teams who prefer a GUI; many protocols (JDBC, JMS, FTP); very common in banks and services companies | developers and CI-first teams; thresholds built in |
| Distributed load | master and workers | controller and remote engines | k6 Cloud or Kubernetes operator |
| Results | web UI, CSV, HTML report | HTML dashboard, JTL files | terminal summary, JSON, Grafana |

The concepts (workload model, think time, correlation, assertions, thresholds, percentiles) are the same in all three. Learn them once; each tool is a few days of practice.

## 5. Load tests in a pipeline

A short "performance smoke" (a few users, one or two minutes) can run on every merge; the full load test runs nightly or before a release, on a production-like environment. Example GitHub Actions step (adapt it to your pipeline; it was not run as part of this course):

```yaml
- name: Performance smoke (fails the job when thresholds are missed)
  run: |
    locust -f locustfile.py --host "$STAGING_URL" --headless -u 10 -r 5 -t 60s --csv results/perf --html results/perf.html --only-summary
- uses: actions/upload-artifact@v4
  if: always()
  with:
    name: performance-report
    path: results/
```

Keep the history: a P95 creeping from 300 to 450 ms over ten builds is a finding, even when every run "passes".

## 6. Assignment (due before the next day)

1. Change the workload mix so 1 in 5 actions is a checkout. Run 20 users for 60 seconds. Which numbers changed, and why?
2. Run the load test with `SHOPEASY_LATENCY_MS=0`. Write three sentences comparing the `/api/products` line with today's results.
3. Add a "search then view the first result" journey to the JMeter plan: a JSON Extractor takes `$.items[0].id` from the search, and the next request uses it. Run it non-GUI and attach the HTML report.
4. Write a one-page performance test report for ShopEasy: workload model, targets, results at 20 and 100 users, the bottleneck, and recommendations.

## 7. Quiz

<details><summary>1. Why does a load test need think time?</summary>

Real users pause between actions. Without think time each virtual user fires requests back to back, so 20 VUs behave like far more people, and the results do not describe real traffic.

</details>

<details><summary>2. What does <code>name="/api/products/[id]"</code> do in Locust?</summary>

It groups requests with different URLs (`/api/products/1`, `/2`, ...) into one line of the report, so you see one set of statistics for "view a product" instead of twelve small ones.

</details>

<details><summary>3. All requests returned 200, but the run failed. How?</summary>

A threshold was missed: response times (P95) were over the target. A slow system that never errors still breaks the SLA.

</details>

<details><summary>4. Why give each virtual user its own account?</summary>

Shared accounts share a cart and orders: users would change each other's data, causing false errors (quantity limits, wrong totals) and unrealistic database locking.

</details>

<details><summary>5. What is correlation in JMeter, and which element does it?</summary>

Taking a dynamic value from a response (a token, an id) and using it in later requests. The JSON Extractor (or Regular Expression Extractor) saves it into a variable such as `${token}`.

</details>

<details><summary>6. Why run JMeter in non-GUI mode for real tests?</summary>

The GUI and its listeners use a lot of memory and CPU, which distorts results and limits the load. The GUI is for building and debugging the plan; `jmeter -n` is for running it.

</details>

<details><summary>7. At 100 users only log-in and register slowed down. What does that tell you?</summary>

The bottleneck is in something only they do: here, CPU-heavy password hashing. Requests that stayed fast (browsing) show the server as a whole was not overloaded.

</details>

## 8. Interview questions with model answers

<details><summary>1. How do you plan a load test?</summary>

Agree the goals and SLA (for example P95 under 800 ms and under 1% errors at 500 users); build the workload model from analytics (journeys, mix, think time, peak users); prepare test data and a production-like environment; script with correlation and assertions; run a small smoke first, then ramp up; monitor server resources during the run; analyse percentiles, errors and throughput; report findings and bottlenecks, and retest after fixes.

</details>

<details><summary>2. What is the difference between load, stress, spike and soak testing?</summary>

Load: expected peak traffic, to check the targets. Stress: increase beyond the peak until it breaks, to find the limit and see how it recovers. Spike: a sudden jump, like a sale starting. Soak: normal load for hours, to find leaks and slow degradation.

</details>

<details><summary>3. Why are percentiles better than averages?</summary>

Averages hide the slow tail. If 95 requests take 200 ms and 5 take 10 seconds, the average looks acceptable, but 1 user in 20 waits 10 seconds. P95 and P99 show the experience of those users.

</details>

<details><summary>4. Response times grew with users, but CPU, memory and database looked fine. Where do you look?</summary>

At limits that queue requests without using resources: connection pools (database, HTTP clients), thread or worker counts, locks, rate limits, external services, and the load generator itself. Compare which requests slowed down: the ones sharing a resource point to it.

</details>

<details><summary>5. How do you run performance tests in CI/CD?</summary>

A short performance smoke with a few users on every merge, with thresholds that fail the job; full load tests nightly or before releases on a production-like environment; results stored as artifacts and trends tracked over builds, so slow degradation is noticed before it breaks the SLA.

</details>

<details><summary>6. JMeter, Locust or k6: which would you choose?</summary>

The one that fits the team: Locust if the team writes Python tests, k6 for developer-led, CI-first teams, JMeter if the team prefers a GUI, needs protocols beyond HTTP, or already has JMeter plans. The design (workload model, correlation, assertions, thresholds) matters more than the tool.

</details>

## 9. Recap

1. Design the workload first: journeys, mix, users, think time, targets.
2. Each virtual user has its own data; data is prepared before the run.
3. Thresholds turn the SLA into an exit code that can stop a pipeline.
4. Find bottlenecks by comparing which requests slow down and which stay fast.
5. Locust, JMeter and k6 share the same ideas: thread groups/users, samplers/requests, extractors/correlation, assertions/checks, thresholds.
