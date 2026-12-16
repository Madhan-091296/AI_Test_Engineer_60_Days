# Day 59: Capstone Finish and Presentations

AI Test Engineer Course · Phase 8: CI/CD, Real-Time Project, Capstone and Career

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

The first half of today finishes the capstone; the second half is presentations with peer review. Presenting your work clearly is a job skill in its own right: in interviews and at work, people judge your testing by how well you explain what you did, what you found and what it means.

| Block | Time | What happens |
| --- | --- | --- |
| Finish sprint | 60 min | Complete must-haves, measurements, README |
| Presentations | 90 min | 8 minutes per learner: demo, walkthrough, metrics, questions |
| Peer review and wrap-up | 30 min | Feedback forms, lessons learned |

**Learning objectives.** After today you can:

1. Present a technical project in a fixed time with a clear story.
2. Demo live and handle a demo going wrong.
3. Present metrics honestly, including limitations.
4. Give and receive useful peer feedback.

## At work: where today's skill is used

> 🏢 **At work.** You will regularly demo your work to people who are not testers: managers, product owners, clients. They want to know what problem you solved, how well it works and what is still risky, in a few minutes. Today you practise exactly that.

## 1. Final checklist before presenting

- [ ] Fresh clone of the repository installs and runs using only the README steps.
- [ ] CI workflow green (or red for a deliberate gate demo, explained).
- [ ] `docs/results.md` has the numbers you will show.
- [ ] No keys, tokens, auth files or personal data in the repository or its history.
- [ ] A backup of the demo: screenshots or a short recording, in case the live demo fails.

## 2. Presentation structure (8 minutes)

![Presentation structure](../images/d44-presentation.svg)

| Time | Section | What to say |
| --- | --- | --- |
| 0:00 to 0:45 | Problem | What problem does this solve, for whom? One sentence. |
| 0:45 to 2:00 | Design | One diagram. Main components and why you chose them. |
| 2:00 to 4:30 | Live demo | Run the most convincing flow. Narrate what the audience should notice. |
| 4:30 to 6:00 | Metrics | The 3 to 5 numbers that matter, compared with a baseline. |
| 6:00 to 6:45 | Limitations and next steps | What does not work yet; what you would do with another week. |
| 6:45 to 8:00 | Questions | Short, honest answers; "I don't know, but I would find out by..." is fine. |

**Metrics that impress:** comparisons, not raw counts. "Parallel run cut the suite from 6 min 40 s to 1 min 55 s." "Prompt v2 failed the eval gate: coverage fell from 87% to 61%." "The agent gave 1 false pass in 45 runs." "AI drafted 40 test cases; I kept 26, edited 9, deleted 5."

**Honesty wins:** stating limits ("the judge's agreement with my labels was 0.62 kappa, acceptable but not strong") builds more trust than claiming perfection.

## 3. Handling a failed demo

> 💡 **In plain words:** a failed live demo is like a flat tyre on the way to a meeting: stay calm, use the spare (a recording or screenshots), and explain what happened. Interviewers and managers notice how you handle it.

Stay calm, say what should have happened, switch to your backup screenshots or recording, and if useful, debug for 30 seconds aloud: showing how you investigate a failure is a good demonstration of a tester's skills.

## 4. Peer review form

Each learner reviews two presentations:

| Question | Rating (1 to 5) | Comment |
| --- | --- | --- |
| Was the problem clear? | | |
| Was the design easy to follow? | | |
| Did the demo work and show something meaningful? | | |
| Were the metrics convincing and honest? | | |
| Would you use or reuse this? | | |
| One thing done well | | |
| One thing to improve | | |

## 5. After the presentations

- Update the README with feedback you agree with.
- Pin the repository on your GitHub profile.
- Write a short LinkedIn post or portfolio entry: problem, approach, one key result, link (Day 60).

## 6. Interview questions this prepares you for

<details><summary>1. Tell me about a project you are proud of.</summary>

Use your capstone with the STAR format: Situation (the problem), Task (your goal), Action (design and key decisions, including how you used AI), Result (the numbers and what you learned). Keep it to about 2 minutes.

</details>

<details><summary>2. What was the hardest problem in your project, and how did you solve it?</summary>

Pick a real one: a flaky test, an agent false pass, a judge that disagreed with humans. Explain how you diagnosed it (evidence), what you tried, and the measured result.

</details>

<details><summary>3. What would you do differently?</summary>

Show reflection: for example, "measure from day one", "write the golden dataset before building the generator", or "add tracing earlier to debug the agent".

</details>

## 7. Recap

1. A project only counts if others can run it and understand it.
2. Tell a story: problem, design, demo, metrics, limitations.
3. Use comparisons and honest numbers.
4. Always have a backup for the live demo.
5. Turn the capstone into your portfolio and interview story.
