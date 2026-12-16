# Test Design Rounds: "How would you test X?"

Product companies ask this in almost every QA and SDET loop. The system is big (a payment flow, a chat app, an AI assistant) and you have 45 minutes. They are not counting test cases. They are scoring how you think: whether you clarify, structure, prioritise by risk, and cover the layers a junior candidate forgets (scale, failure, security, production).

## The 7-step method

| Step | Time | What you do | Phrases that help |
| --- | --- | --- | --- |
| 1. Clarify | 5 min | Users, platforms, scale, what is in scope, what "working" means | "Before I start: who uses it, how many, on which platforms? Is X in scope?" |
| 2. Model the system | 5 min | Draw the main components and the data flow | "I'll assume a client, an API, a service, a database, a cache and a queue. Correct me if not." |
| 3. Find the risks | 5 min | What can go wrong, and how bad it is (impact × likelihood) | "The worst failures here are losing money, losing data and leaking data, so I'll start there." |
| 4. Functional tests by layer | 10 min | Unit, API, UI, end to end; positive, negative, boundary, state | "At the API level I'd check... At the UI level only the critical journeys." |
| 5. Non-functional | 10 min | Performance, scale, reliability, security, privacy, accessibility, compatibility, localisation | "For performance I'd define a target first, say P95 under 300 ms at 2x peak." |
| 6. Automation and data | 5 min | Test pyramid, test data, environments, mocks and contract tests, CI | "Most checks go in fast API tests; the UI suite stays small." |
| 7. Production | 5 min | Feature flags, canary, monitoring, alerts, rollback, the metrics you watch | "Testing doesn't stop at release: I'd watch error rate and P95 for the canary." |

Finish with a 30-second summary: "The three risks I'd test first are..., because...". Interviewers often decide on that summary.

**The non-functional checklist** (say it in this order so you don't forget one): performance and load; scalability; reliability and failover; data integrity; security; privacy and compliance; accessibility; compatibility (browsers, devices, OS versions, networks); localisation; observability; cost.

---

## Round 1 (fully worked): a URL shortener

*"How would you test a URL shortener like the ones that turn a long link into a short one?"*

**1. Clarify.** Users paste a long URL and get a short one; visiting the short URL redirects. Questions: Do users log in? Custom aliases? Expiry? Click analytics? Scale: say 100 million new links a month, read-heavy at 100:1. Web and API. Redirect must be fast.

**2. Model.** Client → API (create) → ID generator → database (short code → long URL) → cache in front for reads → redirect service (HTTP 301/302) → analytics events onto a queue → analytics store.

**3. Risks, highest first.**

| Risk | Why it matters |
| --- | --- |
| Short code collision: two URLs get the same code | Users are sent to the wrong site; security issue |
| Redirect to malicious URLs (phishing, `javascript:`) | Abuse of your domain, users harmed, domain blocklisted |
| Redirect latency or outage | Every shared link breaks at once |
| Lost mappings (data loss) | Links already printed and shared stop working forever |
| Enumeration: guessing codes reveals private links | Privacy breach |

**4. Functional tests.**

| Layer | Tests |
| --- | --- |
| Unit | Code generator: length, allowed alphabet, no ambiguous characters if required; base62 encode/decode round trip |
| API: create | Valid http/https URL → 201 with a code; same URL twice → same or new code (as specified); invalid URL, empty, too long (2,048+), unsupported schemes (`javascript:`, `data:`, `file:`) → 400; custom alias taken → 409; alias with reserved words (`admin`, `api`) refused |
| API: redirect | Existing code → 301/302 with the right `Location`; unknown code → 404 page; expired link → 410; case sensitivity as specified; trailing slash and query strings handled |
| UI | Create, copy button, error messages, QR code if present |
| Analytics | One click = one event; bots filtered as specified; counts eventually correct |

**5. Non-functional.** Redirect P95 under 50 ms at 2x peak from the cache; behaviour on cache miss and with the cache down; collision test generating millions of codes; database failover with no lost writes; abuse: rate limits on creation, malicious URL scanning, codes not sequential; HTTPS everywhere; GDPR delete for a user's links.

**6. Automation and data.** Unit and API tests in CI on every commit; a contract test for the redirect response; a nightly load test; synthetic test URLs on a domain you control; no production user URLs in test data.

**7. Production.** Canary new versions to 1% of redirects; alert on 5xx rate, P95, and 404 spike (a 404 spike can mean lost data); a synthetic monitor that creates and follows a link every minute.

**Follow-ups to expect:** "How do you test there are no collisions at 100 million a month?" (property tests on the generator, a uniqueness constraint in the database and a test that the API handles the constraint violation, a load test that generates at scale and counts duplicates). "What if the cache returns a stale mapping after a link is deleted?" (test cache invalidation; TTL; check deletion end to end).

---

## Rounds 2-12 (in brief)

Use the same 7 steps. Each round below lists what is special about it: the clarifying questions that matter, the top risks and the tests a strong answer includes.

<details><summary><b>Round 2: checkout and payments for an online store</b></summary>

- **Clarify:** payment methods (card, wallet, cash on delivery), currencies, taxes by region, coupons, guest checkout, the payment provider.
- **Top risks:** charging twice; charging without creating the order (or the reverse); wrong totals (tax, rounding, coupons); card data exposure; overselling stock.
- **Key tests:** idempotency key on payment (double-click, retry after timeout, browser back); provider timeouts and late webhooks; partial failures (payment succeeds, order service down → reconciliation job); totals at currency boundaries and rounding; coupon stacking, expiry, minimum order; stock reservation with two buyers for the last item; 3-D Secure flows; refunds and partial refunds.
- **Non-functional:** PCI DSS scope (card data never touches your servers if you use hosted fields); load at sale-day peak; fraud and velocity checks.
- **Production:** reconcile orders against provider settlements daily; alert on payment success rate per method.

</details>

<details><summary><b>Round 3: login and authentication (password, OTP, social sign-in)</b></summary>

- **Clarify:** methods, MFA, session length, devices, account recovery.
- **Top risks:** account takeover; user enumeration; brute force; session fixation; lockout of real users.
- **Key tests:** generic error for wrong user vs wrong password; rate limiting and lockout with unlock; OTP expiry, reuse, wrong-code attempts, resend limits; password reset token single-use and expiry; session invalidated on logout and password change (all devices); secure, HttpOnly, SameSite cookies; social sign-in account linking; CSRF on login forms.
- **Non-functional:** login P95 under load spikes (Monday 9 a.m.); accessibility of OTP inputs and CAPTCHA alternatives.

</details>

<details><summary><b>Round 4: search with autocomplete</b></summary>

- **Clarify:** what is searched, ranking rules, typo tolerance, languages, personalisation.
- **Top risks:** irrelevant or offensive suggestions; slow suggestions; stale index; leaking private items.
- **Key tests:** relevance on a golden query set with expected top results (measure precision@k, not pass/fail per query); typos, plurals, synonyms, special characters, very long input, empty query; debounce (not one request per keystroke); out-of-order responses (the reply for "ca" arrives after "cat"); index freshness after an update or delete; permissions filtered in results.
- **Non-functional:** P95 per keystroke under 100 ms; Unicode and right-to-left languages; screen reader announcements for suggestions.

</details>

<details><summary><b>Round 5: file upload and sharing</b></summary>

- **Clarify:** file types and size limits, resumable uploads, sharing model (link, people, public), versioning.
- **Top risks:** data loss or corruption; sharing leaks (link works after access removed); malware; storage quota bugs.
- **Key tests:** checksum after upload and download; resume after network drop; 0 bytes, exactly the limit, limit + 1; file names with Unicode, spaces, `../`; MIME type spoofing (an .exe renamed .jpg); permissions matrix (owner, editor, viewer, link, removed user); concurrent edits and version conflicts; delete, trash, restore.
- **Non-functional:** throughput for large files; slow and flaky networks; virus scanning latency; encryption at rest and in transit.

</details>

<details><summary><b>Round 6: a chat and messaging app</b></summary>

- **Clarify:** one-to-one and groups, delivery receipts, offline, media, end-to-end encryption, devices per user.
- **Top risks:** lost or duplicated messages; wrong order; messages to the wrong person; notification leaks of private content.
- **Key tests:** order with concurrent senders and clock skew; offline send queue then reconnect; delivery and read receipts state machine; same account on two devices; group membership changes while messages are in flight; very long messages, emoji, links, mentions; blocking; message delete for everyone.
- **Non-functional:** fan-out to large groups; reconnect storms after an outage; battery and data use on mobile; push notification delays.

</details>

<details><summary><b>Round 7: ride booking and driver matching</b></summary>

- **Clarify:** cities, ride types, pricing (surge), payments, cancellation rules.
- **Top risks:** no match or wrong match; one driver assigned two rides; wrong fare; location privacy; safety features failing.
- **Key tests:** state machine (requested → matched → arriving → in trip → completed / cancelled at every state); concurrency when two riders request the same driver; GPS drift, tunnels, location permission off; surge pricing boundaries and the price shown vs charged; cancellations and fees by state; time zones at midnight and daylight-saving changes.
- **Non-functional:** matching latency at peak; simulation with synthetic drivers and riders (you cannot test this manually); failover of the matching service.

</details>

<details><summary><b>Round 8: a notification service (email, SMS, push)</b></summary>

- **Clarify:** channels, templates, user preferences, priority (OTP vs marketing), providers.
- **Top risks:** OTPs late or missing; duplicates; sending to users who opted out; wrong language or broken templates.
- **Key tests:** preference and quiet-hour rules; template rendering with missing variables; retries with backoff on provider failure, and no duplicate on retry; dead-letter queue; priority ordering under backlog; unsubscribe link works; rate limits per user.
- **Non-functional:** backlog drain time after an outage; provider failover; compliance (opt-in, local SMS rules).

</details>

<details><summary><b>Round 9: video streaming</b></summary>

- **Clarify:** live or on-demand, devices, DRM, offline downloads.
- **Top risks:** buffering; playback failure on some devices; DRM bypass; wrong content for region or age rating.
- **Key tests:** adaptive bitrate switching under bandwidth changes (network shaping); seek, pause, resume across devices; subtitles and audio tracks; geo-restrictions; parental controls; download expiry.
- **Non-functional:** time to first frame, rebuffering ratio, CDN failover; device matrix by usage data.

</details>

<details><summary><b>Round 10: an API rate limiter or gateway</b></summary>

- **Clarify:** limits per user, per key, per IP; algorithm (fixed window, sliding window, token bucket); distributed or single node.
- **Top risks:** blocking real users; letting abuse through; limiter outage blocking everything (fail open or fail closed?).
- **Key tests:** exactly at the limit, limit + 1, after the window; the burst at a fixed-window boundary; correct `429` with `Retry-After`; per-key isolation; clock skew between nodes; behaviour when the shared store (e.g. Redis) is down; config change without restart. Use a fake clock (see [coding problem 40](../coding/problems/p07_tester_problems.py)).
- **Non-functional:** added latency per request; accuracy across many nodes.

</details>

<details><summary><b>Round 11 (AI): an LLM support chatbot with RAG</b></summary>

- **Clarify:** what it may answer, the knowledge sources, languages, escalation to a human, what actions it can take.
- **Top risks:** hallucinated policies and prices; answering from stale documents; prompt injection (direct, and through documents); leaking personal data; harmful or off-brand replies; over-refusal.
- **Key tests:** a golden dataset with references and critical cases (Day 38); retrieval metrics separately from answer quality (Day 38); rules plus similarity plus an LLM judge calibrated against humans (Days 39-40); "I don't know" when the answer is not in the documents; red-team set for injection and data leaks (Day 41); consistency over repeated runs; end-to-end through the real API and UI (Day 40, section 4).
- **Non-functional:** latency P95 and cost per conversation; regression gate in CI when the prompt, model or documents change; monitoring of thumbs-down rate and escalation rate in production.

</details>

<details><summary><b>Round 12 (AI): an AI agent that can take actions (refunds, bookings)</b></summary>

- **Clarify:** which tools, which actions change data, approval rules, limits per action.
- **Top risks:** wrong action, or action on the wrong customer; actions triggered by injected text; loops; cost blow-ups; unclear audit trail.
- **Key tests:** tool contracts and safety (Day 31, tool development): validation, previews, idempotency, refusals; host-side approval for money-moving actions; tool-selection eval; trajectory checks (did it call the tools in a sensible order, within the step limit?); injection through tool results; permissions per user role; full audit log of every call.
- **Non-functional:** step, time and cost limits; behaviour when a tool is slow or down; rollback of partial actions.

</details>

## Smaller "test this object" questions

Some interviews start small: a pen, a lift, a vending machine, a login form, a calculator. Use the same structure in miniature: clarify (who, where, what it must do), functional (normal use, boundaries, invalid input, state changes), non-functional (load, durability, safety, accessibility, environment), and end with what you would test first. For a lift: capacity at the limit, requests from many floors at once, door sensor safety, power failure, fire mode, accessibility (braille, audio), and the scheduling fairness nobody thinks of.

## Practise

1. Record yourself answering Round 1 in 45 minutes without notes. Compare with the worked answer: which of the 7 steps did you skip?
2. Pick any app on your phone and write a one-page plan with the 7 steps.
3. Pair up: one person is the interviewer and pushes back with the follow-ups ("what if the cache is down?"). Score with the rubric in [../README.md](../README.md).
