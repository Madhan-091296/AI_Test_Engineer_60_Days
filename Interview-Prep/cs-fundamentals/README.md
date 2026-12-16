# CS Fundamentals for Testers

Product companies expect a tester to understand why a bug happens, not only that it happens. These are the topics that come up most, each with the questions you are likely to be asked. Answers are short on purpose: learn them, then explain them in your own words.

```bash
python sql_practice.py                 # 11 SQL questions with answers and lessons
pytest -q -p no:cacheprovider          # 12 tests that check the answers
```

## 1. How the web works

**"What happens when you type a URL and press Enter?"** (asked very often)

1. The browser parses the URL and checks its caches.
2. **DNS** turns the host name into an IP address (browser cache → OS → resolver → root → TLD → authoritative server).
3. A **TCP** connection opens (three-way handshake), then **TLS** negotiates encryption and checks the certificate. HTTP/3 uses QUIC over UDP instead.
4. The browser sends an **HTTP request**; it may pass a CDN, load balancer, gateway and several services.
5. The server responds; the browser parses HTML, loads CSS, JS and images (more requests), builds the DOM, runs scripts and paints.

Where bugs hide at each step: DNS (wrong record, TTL after a migration), TLS (expired certificate, mixed content), load balancer (sticky sessions, health checks), CDN (stale cache), browser (CORS, cookies, caching headers).

| Topic | What to know |
| --- | --- |
| HTTP methods | GET, HEAD, PUT and DELETE are **idempotent** (repeating has the same effect); POST is not; PATCH may not be. Safe methods (GET, HEAD) change nothing |
| Status codes | 200, 201, 204; 301 vs 302 vs 304; 400, 401 (who are you?) vs 403 (you may not), 404, 409, 422, 429; 500, 502, 503, 504 |
| Headers | `Content-Type`, `Authorization`, `Cache-Control`, `ETag`, `Set-Cookie`, `Retry-After`, CORS headers |
| Cookies, sessions, tokens | Session id in a cookie vs a JWT; `HttpOnly`, `Secure`, `SameSite`; why a JWT cannot simply be revoked |
| CORS | The browser blocks cross-origin reads unless the server allows them; it is not a server-side security control |
| REST vs GraphQL vs gRPC | Resources and verbs; one endpoint with typed queries; binary contracts over HTTP/2 |
| WebSockets | A long-lived two-way connection; test reconnects and message order |

**Questions:** Why is PUT idempotent but POST is not, and how do you make a POST payment safe to retry? (An idempotency key.) What is the difference between 401 and 403? Why does a 502 appear when your service is fine? (The proxy could not get a valid response from upstream: timeouts, crashes, wrong port.)

## 2. Databases

| Topic | What to know |
| --- | --- |
| ACID | Atomicity (all or nothing), Consistency (rules hold), Isolation (concurrent transactions don't interfere, to a level), Durability (committed means saved) |
| Isolation levels and anomalies | Read uncommitted (dirty reads), read committed (non-repeatable reads), repeatable read (phantoms), serialisable. Lost updates happen when two transactions read then write the same row |
| Indexes | Speed up reads, slow down writes; a B-tree index helps `=`, ranges and `ORDER BY` on its leading columns; functions on the column (`LOWER(email)`) can stop it being used |
| Joins | Inner, left, right, full; anti-join with `LEFT JOIN ... IS NULL`; self-join |
| Normalisation | Remove duplication to avoid update anomalies; denormalise on purpose for read speed |
| SQL vs NoSQL | Schema and joins vs flexible documents, key-value, wide-column; consistency trade-offs |
| Migrations | Test forward and backward migration, with production-like data volume |

**Questions:** Two users buy the last item at the same moment: what can go wrong and how do you test it? (Lost update or oversell; test with concurrent requests; fix with row locks, an atomic `UPDATE ... WHERE stock > 0`, or optimistic locking with a version column.) How would you find duplicate records? (See `duplicate_emails` in [sql_practice.py](sql_practice.py).) What makes a query slow? (No index, a function on the indexed column, large scans, N+1 queries from the application.)

**SQL practice** in [sql_practice.py](sql_practice.py): duplicates, anti-joins, orphan rows, counting with zeros, second highest, reconciliation of totals, failure rate, latest per group (`ROW_NUMBER`), self-join, `LAG` for slowdowns, running totals.

## 3. Caching

| Topic | What to know |
| --- | --- |
| Where | Browser, CDN, reverse proxy, application (Redis, Memcached), database |
| Patterns | Cache-aside, write-through, write-behind |
| Invalidation | TTL, explicit delete on write, versioned keys. The classic bugs: stale data after an update, and a cache that keeps a deleted item |
| Failure modes | Cache stampede (many misses at once after expiry), hot keys, cache down → database overload |
| Eviction | LRU, LFU, TTL; see [coding problem 39](../coding/problems/p07_tester_problems.py) |

**Questions:** A user updates their profile but still sees the old name: where do you look? (Every cache layer between the browser and the database; the invalidation path after the write; TTLs.) How do you test caching? (Hit and miss paths, invalidation on update and delete, the cache being down, expiry boundaries, and that private data is never cached publicly.)

## 4. Queues and distributed systems

| Topic | What to know |
| --- | --- |
| Why queues | Decouple services, absorb spikes, retry work |
| Delivery | At-most-once, at-least-once (most common: consumers must be idempotent), "exactly once" in practice means at-least-once plus deduplication |
| Ordering | Usually only within a partition or key |
| Dead-letter queue | Where messages go after repeated failures; test that they arrive there and can be replayed |
| CAP | During a network partition you choose consistency or availability |
| Eventual consistency | Reads may be stale for a while: tests must poll with a timeout, not assert immediately |
| Retries | Exponential backoff with jitter; retry only transient errors; see [coding problem 41](../coding/problems/p07_tester_problems.py) |
| Timeouts and circuit breakers | Every remote call needs a timeout; a breaker stops calling a failing service |

**Questions:** How do you test an at-least-once consumer? (Deliver the same message twice and check one effect; kill the consumer mid-processing; check the dead-letter queue.) Why do tests of eventually consistent systems flake, and what do you do? (They assert before the data arrives; poll with a deadline, or assert on events.)

## 5. Operating systems and concurrency

| Topic | What to know |
| --- | --- |
| Process vs thread | Separate memory vs shared memory in one process |
| Race condition | The result depends on timing; shows up as flaky tests and rare production bugs |
| Deadlock | Two threads each wait for a lock the other holds; four conditions: mutual exclusion, hold and wait, no preemption, circular wait |
| Async I/O | One thread, many waiting tasks (asyncio, Node.js); good for I/O, not for CPU work |
| Memory | Stack vs heap; leaks in long-running services; test with soak tests |

**Questions:** A test passes alone but fails in parallel: why? (Shared state: the same test user, files, database rows, ports or global variables; tests depending on order.) How do you find a memory leak? (A soak test that watches memory over hours; heap snapshots before and after.)

## 6. Python depth

| Question | Answer in one line |
| --- | --- |
| Mutable default argument `def f(x=[])` | The list is created once and shared by every call; use `None` and create inside |
| `is` vs `==` | Identity vs equality; use `is` only for `None` |
| List vs tuple vs set vs dict | Ordered mutable; ordered immutable and hashable; unique unordered with O(1) lookup; key-value with O(1) lookup |
| Shallow vs deep copy | `copy.copy` copies the outer object only; nested objects are shared; `copy.deepcopy` copies all |
| Generators | `yield` produces values lazily; constant memory for big files |
| Decorators | A function that wraps another; pytest fixtures and `@retry` are examples |
| Context managers | `with` guarantees cleanup (`__enter__` and `__exit__`); fixtures with `yield` work the same way |
| The GIL | Only one thread runs Python bytecode at a time in CPython; threads help I/O-bound work; use processes for CPU-bound work (pytest-xdist uses processes) |
| `*args`, `**kwargs` | Extra positional and keyword arguments |
| Exceptions | Catch specific exceptions; `finally` always runs; never `except:` without a type |
| `1 == True` | True in Python, because `bool` is a subclass of `int`; a contract test must compare types too (see `json_diff`) |

## 7. Security basics every tester should know

The OWASP Top 10 and the testing approach are in Day 29. In interviews, be able to explain with one test each: injection (SQL, command, prompt), broken access control (change the id in the URL: IDOR), XSS (stored and reflected), CSRF, SSRF, insecure direct object references, secrets in code or logs, and rate limiting on login.
