# Day 12: Negative, Edge and Exploratory Testing with AI

AI Test Engineer Course · Phase 2: AI for Manual Testing

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Scripted tests check what you expected. Exploratory testing finds what nobody expected, and it is where experienced testers find the most serious bugs. Today you learn structured exploratory testing with charters and heuristics, and how to use AI as a brainstorming partner ("what would break this?").

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Negative and edge testing, exploratory testing, charters, sessions, heuristics, AI as a partner |
| Hands-on lab | 90 min | One 45-minute AI-assisted exploratory session with notes, plus debrief |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Design negative and edge tests systematically.
2. Write an exploratory test charter.
3. Run a time-boxed session and take useful notes.
4. Apply heuristics such as SFDIPOT and the "goldilocks" heuristic.
5. Use AI to generate attack ideas and to summarise session notes.

**Before you start.** Day 3 done.

## At work: where today's skill is used

> 🏢 **At work.** Release is Friday and every scripted test passes. You get one hour of free exploration on the new checkout. In 20 minutes you discover that pressing the browser's Back button after paying charges the card twice. Scripted tests follow a map; exploratory testing is how you find the roads nobody drew.

## 1. Negative and edge testing

> 💡 **In plain words:** **negative testing** is trying the wrong key in the lock to make sure it stays locked. **Edge testing** is the very first and last step of a staircase, where people trip.

- **Negative testing:** invalid input or actions. The system must reject them gracefully: a clear message, no crash, no corrupted data.
- **Edge testing:** valid but unusual conditions at the extremes: maximum length, first or last item, zero, midnight, leap day.

Negative and edge testing ideas by area:

| Area | Ideas |
| --- | --- |
| Input fields | Empty, spaces, too long, special characters, emoji, other scripts, pasted text with line breaks, HTML or SQL strings |
| Numbers | 0, negative, decimals, very large, scientific notation (1e9), leading zeros |
| Actions | Double click, rapid repeated clicks, back button, refresh, closing the tab mid-flow |
| Session | Timeout, logout in another tab, two tabs editing the same thing |
| Network | Slow 3G, offline mid-request (use browser DevTools > Network > Throttling) |
| Dates and time | Leap years, month ends, time zones, daylight saving, end of year |
| Permissions | Open a URL meant for another user or role, edit IDs in URLs |
| Data states | Empty list, one item, maximum items, deleted item still in cart |

## 2. Exploratory testing

> 💡 **In plain words:** exploratory testing is a detective walking the crime scene: learning, guessing and testing at the same time, writing down every clue, instead of following a fixed checklist.

Exploratory testing is simultaneous learning, test design and test execution. It is not random clicking: it is focused by a **charter** and limited by **time**.

### Session-based test management (SBTM)

![Exploratory session cycle](../images/d12-session.svg)

1. **Charter:** the mission for one session.
2. **Time box:** 45 to 90 minutes, without interruptions.
3. **Notes:** what you tested, what you found, questions, ideas.
4. **Debrief:** share findings with the lead; decide follow-ups.

### Writing a charter

Format: **Explore** *target* **with** *resources* **to discover** *information*.

> Explore the Sauce Demo cart **with** different users and rapid actions **to discover** problems with item counts and state.

> Explore checkout **with** invalid and unusual inputs and the browser back button **to discover** data and navigation bugs.

### Session notes template

```
Charter:
Tester:              Date:            Duration:
Areas covered:
Test ideas tried (with result):
Bugs found (one line each, with screenshot reference):
Questions / unclear behaviour:
Ideas for next session:
% of time: testing __ / bug investigation __ / setup __
```

## 3. Heuristics

![SFDIPOT heuristic](../images/d12-sfdipot.svg)

> 💡 **In plain words:** a heuristic is a rule of thumb, like a doctor's "check the usual suspects first". Memorable lists (for example, think about Users, Data, Time, Interruptions) help you remember what to try.

Heuristics are memory aids for test ideas.

**SFDIPOT ("San Francisco Depot")**, product elements to explore:

| Letter | Element | Sauce Demo example |
| --- | --- | --- |
| S | Structure | Pages, images, links, files |
| F | Function | Login, sort, add to cart, checkout |
| D | Data | Product prices, user data, postal code |
| I | Interfaces | UI, browser storage, URLs |
| P | Platform | Browsers, screen sizes, mobile |
| O | Operations | How real users shop: in a hurry, comparing, abandoning |
| T | Time | Slow responses, session expiry, order of actions |

**Other useful heuristics:**

- **Goldilocks:** too big, too small, just right (for every input).
- **CRUD:** Create, Read, Update, Delete every object, in odd orders (delete then read).
- **Interrupt:** stop every flow halfway in every possible way.
- **Follow the data:** enter a value and check everywhere it appears later.
- **Personas:** the hurried user, the first-time user, the malicious user, the user with a screen reader.

## 4. AI as an exploratory partner

AI is very good at generating attack ideas. Use it before and after a session.

**Before: "what would break this?"**

```
You are an expert exploratory tester. I am testing the cart of an e-commerce site
(add, remove, item badge count, continue shopping, checkout button).
List 25 specific test ideas most likely to find bugs, grouped by:
input/data, rapid or repeated actions, navigation and state, multiple tabs, session, platform.
For each idea give one line on why it might find a bug.
Do not include ideas that need access to the source code.
```

**During:** describe odd behaviour and ask "what else should I try to narrow this down?"

**After:** paste your rough notes (no confidential data) and ask AI to turn them into a session report and draft bug reports.

Remember: AI cannot see your app. It suggests; you explore and judge.

## 5. Hands-on lab: a 45-minute AI-assisted session (90 min)

### Step 1: Prepare (15 min)

Pick one charter from section 2. Ask AI for 25 attack ideas using the prompt above. Pick the 10 you think are most promising.

### Step 2: Explore (45 min, time-boxed)

App: https://www.saucedemo.com. Use `standard_user`, `problem_user`, `error_user` and `performance_glitch_user`. Take notes with the template as you go. Take screenshots of anything odd.

Hints: add and remove the same item quickly; use the browser back button after checkout; open the cart in two tabs; try the site at a 375-pixel-wide window (DevTools device toolbar); try to open `/inventory.html` after logout.

### Step 3: Write up (15 min)

Use AI to turn your notes into a clean session report. Check it has not added anything you did not observe.

### Step 4: Debrief (15 min)

Each pair shares their best bug and one idea from AI that turned out useful, and one that was useless.

## 6. Assignment (due before Day 13)

1. Run a second 45-minute session on Sauce Demo's sorting and product detail pages. Submit the session notes and the report.
2. Write 3 charters for an app you use daily.
3. Write 20 negative and edge test ideas for a file upload feature (profile photo, max 2 MB, JPG or PNG).

## 7. Quiz

<details><summary>1. What is the difference between negative and edge testing?</summary>

Negative testing uses invalid inputs or actions that must be rejected. Edge testing uses valid but extreme or unusual conditions that must still work.

</details>

<details><summary>2. What are the three parts of a charter?</summary>

The target to explore, the resources or techniques to use, and the information to discover.

</details>

<details><summary>3. Is exploratory testing the same as ad hoc testing?</summary>

No. Exploratory testing is structured: it has a charter, a time box, notes and a debrief. Ad hoc testing has no plan or documentation.

</details>

<details><summary>4. What does SFDIPOT stand for?</summary>

Structure, Function, Data, Interfaces, Platform, Operations, Time.

</details>

<details><summary>5. Give two "interrupt" test ideas for checkout.</summary>

Press the back button on the overview page; let the session time out before clicking Finish; close the tab and reopen the URL.

</details>

<details><summary>6. What can AI not do in exploratory testing?</summary>

It cannot see or use your app, so it cannot observe behaviour or judge what is a bug. It only suggests ideas and helps write up results.

</details>

## 8. Interview questions with model answers

<details><summary>1. What is exploratory testing, and when do you use it?</summary>

Simultaneous learning, design and execution, guided by a charter and time box. I use it on new features, when requirements are thin, after scripted tests pass, and to find risk areas for new scripted tests.

</details>

<details><summary>2. How do you document exploratory testing?</summary>

With session-based test management: a charter, a time-boxed session, notes of what was tested, bugs, questions and ideas, and a debrief with the lead.

</details>

<details><summary>3. Tell me about an interesting bug you found.</summary>

Use the STAR format: Situation, Task, Action, Result. For example: while exploring the cart with two tabs, I removed an item in one tab and checked out in the other; the order included the removed item. It was a high-severity data consistency bug; it was fixed and added to the regression suite.

</details>

## 9. Recap

1. Negative tests check rejection; edge tests check extremes that must still work.
2. Exploratory testing is structured: charter, time box, notes, debrief.
3. Heuristics like SFDIPOT and goldilocks generate ideas fast.
4. AI is a strong brainstorming partner but cannot see your app.
5. The best bugs come from following curiosity, then writing it down.
