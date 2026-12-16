# Behavioural and Hiring Manager Rounds

Product companies weigh this round as heavily as the technical ones. They want evidence that you take ownership, work well with developers and product managers, raise quality without blocking delivery, and learn from mistakes. Evidence means specific stories from your own work, told in a clear structure.

## The STAR method

| Part | What to say | Share of the answer |
| --- | --- | --- |
| **S**ituation | The context in one or two sentences: team, product, timeline | 10% |
| **T**ask | What you were responsible for | 10% |
| **A**ction | What **you** did, step by step: say "I", not "we" | 60% |
| **R**esult | The outcome with a number if possible, and what you learnt | 20% |

Two minutes per answer is right. Stop, and let the interviewer ask follow-ups.

**Common mistakes:** "we" all the way through (they cannot tell what you did); no result; a story where nothing was hard; blaming others; a "weakness" that is really a strength ("I work too hard").

## Build a story bank

Write 8-10 stories before any interview. Each story can answer several questions. Fill in this table:

| Story | Situation in one line | Your actions | Result (number) | Questions it answers |
| --- | --- | --- | --- | --- |
| Critical bug found late | Payment bug found two days before release | Reproduced it, measured impact, proposed a feature flag, tested the fix | Release on time, flag off for one payment method, no incidents | Pressure, judgement, conflict, impact |
| Flaky suite | 18% of CI runs failed for no reason | Tagged and measured flaky tests, fixed waits and test data, added quarantine | Flake rate 18% → 2%; developers trusted CI again | Ownership, technical depth, influence |
| AI eval gate | A prompt change made the chatbot invent refund rules | Built a golden dataset and a CI gate with critical cases | Caught 3 bad prompt changes before release | Initiative, learning, AI testing |
| ... | | | | |

Course projects count. The capstone (Days 43-44), the Phase 7 eval gate and the AI QA Copilot are good sources of stories if you do not yet have industry experience.

## 15 common questions with model answers

<details><summary>1. Tell me about yourself.</summary>

Present, past, future in 90 seconds. "I'm a QA engineer focused on automation and testing AI systems. Recently I built [a framework / an eval gate] that [result]. Before that I [relevant past]. I'm looking for a role where I can [what this company offers that matches], which is why I applied here." Tailor the last sentence to the company.

</details>

<details><summary>2. Tell me about the most important bug you found.</summary>

Choose a bug with real impact and say how you found it, not only what it was. S: "Two days before a release, in exploratory testing of checkout..." T: "I owned payment testing." A: "I noticed totals were off by a cent for some coupons, found the pattern (rounding per line instead of per order), wrote a minimal reproduction, estimated how many orders were affected from production data, and paired with the developer on the fix and the tests." R: "Fixed before release; I added rounding cases to the regression suite. It would have affected about 4% of orders."

</details>

<details><summary>3. Tell me about a disagreement with a developer.</summary>

Show respect, data and a shared goal. "A developer closed my bug as 'cannot reproduce'. Instead of reopening it, I recorded a video, captured the network log and found it only happened with a slow connection. I sat with him, we reproduced it with network throttling, and he found the race condition. Since then we agreed every bug gets environment details and a log, which cut back-and-forth on bugs noticeably."

</details>

<details><summary>4. Tell me about a time you missed a bug that reached production.</summary>

Own it, show the fix and the system change. "A time zone bug in order history reached production. I had tested only in IST. I helped find affected users, wrote the tests that would have caught it, and added a CI job that runs date-related tests in three time zones. The lesson: when a feature involves dates, test the boundaries (midnight, daylight saving) in more than one zone."

</details>

<details><summary>5. How do you decide what to test when there is not enough time?</summary>

Risk-based: impact × likelihood. "I list the features in the change, rate each for business impact and chance of failure (new code, complex code, past bugs), test the top risks deeply, run the automated regression for the rest, and tell the team clearly what I did not test, so the release decision is informed."

</details>

<details><summary>6. Tell me about a time you improved a process.</summary>

Use the flaky-suite or eval-gate story. Give the before and after numbers and how you got others to adopt the change.

</details>

<details><summary>7. Tell me about a time you had to learn something quickly.</summary>

"When our team started building an LLM feature, I had two weeks to learn how to test it. I took a structured course, built a small golden dataset for our feature, and demonstrated an eval gate to the team. It found that a prompt change cut answer accuracy from 92% to 78% before it shipped."

</details>

<details><summary>8. Have you ever pushed back on a release?</summary>

Show judgement, not gatekeeping. "Yes. A critical flow failed for one payment method. Instead of 'block the release', I gave options: release with that method behind a feature flag, or delay by a day. The product manager chose the flag. My job is to make the risk clear; the release decision is shared."

</details>

<details><summary>9. Tell me about a time you worked without clear requirements.</summary>

"The story said 'users can apply some coupons'. I listed my questions (which coupons, stacking, expiry, minimum order), met the product owner for 15 minutes, wrote the answers as acceptance criteria and examples, and the developer and I agreed them before coding. It prevented the rework we had on the previous coupon feature."

</details>

<details><summary>10. What is your biggest weakness?</summary>

A real one, with what you are doing about it. "I used to automate too early, before a feature settled, and spent time maintaining tests for UI that changed. Now I wait for the design to stabilise, start at the API level, and add UI tests for the critical paths only."

</details>

<details><summary>11. Tell me about a time you influenced without authority.</summary>

"Developers saw the UI suite as slow and flaky and ignored failures. I measured it, showed the flake data in a retro, proposed moving 60% of checks to the API level, and paired with two developers on the first conversions. The suite went from 40 to 12 minutes and failures started getting fixed the same day."

</details>

<details><summary>12. How do you work with developers and product managers?</summary>

Early and continuously: three amigos sessions on stories, testability discussions in design, pairing on tricky bugs, sharing risk rather than only bug counts, and making quality a team goal rather than a QA gate.

</details>

<details><summary>13. Why do you want to work here?</summary>

Research the product, use it, and find something to test. "I've used your app for six months. I noticed [a specific quality-related observation]. Your move into [AI feature or new market] is where my experience with [relevant skill] would help."

</details>

<details><summary>14. Where do you see yourself in a few years?</summary>

Show growth in the direction the role offers: "Leading quality for an AI product area: the eval strategy, the tooling and the people", or "Deep technical SDET work on test infrastructure", whichever is true for you.

</details>

<details><summary>15. Tell me about a failure.</summary>

A real failure, owned, with a specific lesson that changed your behaviour since. Do not choose a disaster that suggests poor judgement in the core of the job, and do not choose something trivial.

</details>

## Questions to ask the interviewer

Always ask two or three. Good ones:

1. "How do developers and QA share responsibility for quality here?"
2. "What does the test pyramid look like for your main product today, and what would you like to change?"
3. "How do you test the AI features: is there an eval process before a prompt or model change ships?"
4. "What would success look like for this role after six months?"
5. "What was the last significant production incident, and what changed afterwards?"

## Final checks before the day

- Your story bank is written and practised out loud.
- Your portfolio link works: the GitHub repository, the capstone report, a short demo video.
- You have used the company's product and noted something you would test.
- You know the format and the names of the rounds.
- For remote interviews: camera, microphone, a quiet room, the coding environment tested.
