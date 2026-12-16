# Day 2: Testing Types and Levels

AI Test Engineer Course · Phase 1: Testing Basics and AI Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Today you learn the vocabulary testers use every day: levels of testing (unit to acceptance), functional vs non-functional testing, and the release-time checks (smoke, sanity, regression, retesting). Interviewers ask about these terms more than any other topic.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Test levels, functional vs non-functional, smoke, sanity, regression, retesting |
| Hands-on lab | 90 min | Classify 20 real scenarios into types |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Name the four test levels and say who does each.
2. Tell functional from non-functional testing, with examples of each.
3. Explain the difference between smoke, sanity, regression and retesting.
4. Explain black-box, white-box and grey-box testing.
5. Classify any test scenario into the right type and level.

**Before you start.** Day 1 is done.

## At work: where today's skill is used

> 🏢 **At work.** A bank's mobile app gets a small change: the font on the balance screen. Your lead says "just do a quick smoke and regression before release". Knowing what those words mean decides whether you spend 20 minutes or two days, and whether you check only the balance screen or every money transfer too. Today gives you that vocabulary.

## 1. Test levels

![Test pyramid](../images/d02-test-pyramid.svg)

> 💡 **In plain words:** test levels are like checking a car being built: each part on its own (**unit**), the engine connected to the gearbox (**integration**), the whole car on a test track (**system**), and finally the customer test-drives it (**acceptance**).

| Level | What is tested | Who usually tests | Example on Sauce Demo |
| --- | --- | --- | --- |
| Unit | One function or class, in isolation | Developers | The function that adds tax to a subtotal |
| Integration | Two or more units or services working together | Developers and testers | The cart page reads items saved by the product page |
| System | The whole application, end to end | Testers | Log in, add items, check out, log out |
| User acceptance (UAT) | Whether the system meets business needs | Business users, clients | A store manager confirms checkout matches their process |

Remember the order with the **test pyramid**: many fast unit tests at the bottom, fewer integration tests in the middle, and a small number of slow end-to-end UI tests at the top. A team with mostly UI tests has an "ice cream cone", which is slow and flaky.

Types of UAT:

- **Alpha testing:** done by internal users at the company's site before release.
- **Beta testing:** done by real users in their own environment before the full release.

## 2. Functional vs non-functional testing

![Functional vs non-functional](../images/d02-functional-vs-nonfunctional.svg)

> 💡 **In plain words:** **functional** asks "does the lift go to the floor I pressed?". **Non-functional** asks "how fast, how many people can it carry, is it safe, can a wheelchair user reach the buttons?"

**Functional testing** checks *what* the system does: features and business rules.

**Non-functional testing** checks *how well* it does it: speed, security, usability and more.

| Non-functional type | Question it answers | Example |
| --- | --- | --- |
| Performance | Is it fast enough? | Product page loads in under 2 seconds |
| Load | Does it work at expected traffic? | 1,000 users check out at the same time |
| Stress | Where does it break? | Increase users until errors appear |
| Security | Can it be attacked? | Can a user see another user's orders? |
| Usability | Is it easy to use? | Can a new user check out without help? |
| Accessibility | Can people with disabilities use it? | Works with a screen reader and keyboard only |
| Compatibility | Does it work everywhere? | Chrome, Firefox, Safari, Android, iOS |
| Reliability | Does it keep working? | Runs for 24 hours without crashing |

## 3. Release-time testing: smoke, sanity, regression, retesting

![Smoke, sanity, retesting, regression](../images/d02-release-checks.svg)

> 💡 **In plain words:** after a plumber fixes your kitchen tap: **retesting** is checking that tap again; **regression** is checking the bathroom tap and the shower still work too; **smoke** is a 2-minute "is water coming out at all?"; **sanity** is a quick focused look at the fixed area.

These four are the most confused terms in interviews. Learn them with one scenario: a new build arrives with a fix for a cart bug.

| Type | When | Scope | Scenario example |
| --- | --- | --- | --- |
| Smoke | First, on every new build | Broad and shallow: are the main features alive? | Login, product list, cart and checkout open without crashing |
| Sanity | After a small fix or change | Narrow and deep: is the changed area working? | The cart area works properly after the fix |
| Retesting | After a bug is fixed | Only the failed test case | Re-run the exact steps of the cart bug: it now passes |
| Regression | After any change | Everything that could be affected | Re-run cart, checkout and order total tests to make sure the fix broke nothing else |

Key differences:

- **Retesting** checks that a *bug is fixed*. **Regression** checks that *nothing else broke*.
- **Smoke** decides if the build is testable at all. If smoke fails, the build goes back to developers.
- Regression suites grow over time, which is why they are the first thing teams automate (Phase 3).

## 4. Other common types

- **Black-box testing:** test from the outside, using inputs and outputs, without seeing the code. Most manual testing.
- **White-box testing:** test with knowledge of the code, for example covering every branch. Mostly unit testing.
- **Grey-box testing:** partly informed by internals, for example checking the database after a UI action.
- **Exploratory testing:** learning, designing and testing at the same time, without scripts (Day 12).
- **Ad hoc testing:** informal testing without a plan or documentation.
- **Static testing:** reviewing documents and code without running them. **Dynamic testing:** running the software.
- **Positive testing:** valid inputs, expected to work. **Negative testing:** invalid inputs, expected to be handled gracefully.
- **End-to-end testing:** a full user journey across all components.

## 5. Hands-on lab: classify 20 scenarios (90 min)

For each scenario, write its **level**, whether it is **functional or non-functional**, and the most specific **type**. Some have more than one right answer: write your reason.

| # | Scenario |
| --- | --- |
| 1 | A developer tests the `calculate_tax()` function with 5 inputs |
| 2 | After a new build arrives, check that login, product list and checkout open |
| 3 | Check that the order service saves orders the payment service approved |
| 4 | Run all checkout tests after the discount feature changed |
| 5 | Verify bug #231 (wrong cart count) is fixed using its original steps |
| 6 | 2,000 users browse products at the same time for 30 minutes |
| 7 | A store manager confirms the order flow matches their business process |
| 8 | Try to open `/orders/1002` while logged in as the owner of order 1001 |
| 9 | Use the whole site with only the keyboard |
| 10 | Check the site on Safari on an iPhone |
| 11 | Enter letters in the postal code field and check the error message |
| 12 | Log in, add 3 items, check out and confirm the order total |
| 13 | Review the requirements document for missing rules |
| 14 | Spend 45 minutes exploring the cart with no script |
| 15 | After a payment bug fix, quickly check the payment area in depth |
| 16 | Increase users until the site returns errors, and note the number |
| 17 | 500 real customers try a new version before the full launch |
| 18 | Check that every branch of the discount code logic is executed |
| 19 | Check that a password is stored hashed (never as plain text) in the database after sign-up |
| 20 | Leave the app running for 48 hours and check memory use |

Then discuss in pairs, and collect the scenarios where you disagreed.

<details><summary>Answer key</summary>

1 unit, functional, white-box · 2 system, functional, smoke · 3 integration, functional · 4 system, functional, regression · 5 system, functional, retesting · 6 system, non-functional, load · 7 acceptance, functional, UAT · 8 system, non-functional, security · 9 system, non-functional, accessibility · 10 system, non-functional, compatibility · 11 system, functional, negative · 12 system, functional, end-to-end · 13 static testing (review) · 14 system, exploratory · 15 system, functional, sanity · 16 system, non-functional, stress · 17 acceptance, beta testing · 18 unit, white-box (branch coverage) · 19 integration, grey-box, security · 20 system, non-functional, reliability (endurance or soak)

</details>

## 6. Assignment (due before Day 3)

1. Pick any app you use daily (a food delivery or banking app). Write 2 examples of each: smoke, sanity, regression, retesting, performance, security, usability, compatibility (16 scenarios).
2. Draw the test pyramid for that app, with 2 example tests at each level.

## 7. Quiz

<details><summary>1. What is the difference between retesting and regression testing?</summary>

Retesting checks that a specific fixed bug is now fixed, using the same steps. Regression testing checks that the change did not break other features.

</details>

<details><summary>2. Smoke testing fails on a new build. What happens next?</summary>

The build is rejected and returned to developers. Further testing stops, because the build is not stable enough to test.

</details>

<details><summary>3. Is load testing functional or non-functional?</summary>

Non-functional. It tests how the system performs under expected load, not what features it has.

</details>

<details><summary>4. Who usually performs UAT?</summary>

Business users, clients or product owners: the people who will use the system or who own the requirement.

</details>

<details><summary>5. What is the difference between load and stress testing?</summary>

Load testing checks behaviour at expected traffic. Stress testing pushes past the expected limit to find the breaking point and see how the system fails and recovers.

</details>

<details><summary>6. Why should a test suite look like a pyramid?</summary>

Unit tests are fast, cheap and stable, so you want many. UI end-to-end tests are slow and fragile, so you want few. A pyramid gives fast feedback and a reliable suite.

</details>

<details><summary>7. Is reviewing a requirements document testing?</summary>

Yes, it is static testing: finding defects without running the software.

</details>

<details><summary>8. What is the difference between alpha and beta testing?</summary>

Alpha is done by internal users at the company before release. Beta is done by a group of real external users in their own environment before full release.

</details>

## 8. Interview questions with model answers

<details><summary>1. Explain smoke vs sanity testing with an example.</summary>

Smoke is broad and shallow, done on every new build to check the main features work, for example login, search, cart and checkout open. Sanity is narrow and deep, done after a small change to check that area works, for example testing the coupon feature thoroughly after a coupon bug fix. Smoke decides if the build is testable; sanity decides if the change is good.

</details>

<details><summary>2. What is regression testing, and why is it a good candidate for automation?</summary>

Regression testing re-runs existing tests after a change to catch side effects. It runs often, the steps are stable, and the suite keeps growing, so automating it saves the most time and gives fast feedback on every build.

</details>

<details><summary>3. What test levels exist, and which one do you do as a tester?</summary>

Unit, integration, system and acceptance. Testers mainly do system testing and some integration testing (APIs, services), and support UAT. Developers own unit tests, though SDETs often review them.

</details>

<details><summary>4. What is end-to-end testing?</summary>

Testing a complete user journey across all components, for example log in, search, add to cart, pay, and receive the confirmation email. It checks that the whole system works together like a real user would use it.

</details>

<details><summary>5. Give examples of non-functional testing you have done.</summary>

Answer with real ones; if you are new to testing, use work from this course (Days 37 to 40 and the industry modules give you real examples). For example: checked page load times with browser DevTools, tested on Chrome, Firefox and mobile, checked keyboard-only navigation, tried to access another user's data by changing an ID in the URL.

</details>

## 9. Recap

1. Four levels: unit, integration, system, acceptance; keep the pyramid shape.
2. Functional tests check what the system does; non-functional tests check how well.
3. Smoke = is the build alive; sanity = is the change OK; retesting = is the bug fixed; regression = did anything else break.
4. Black-box tests behaviour, white-box tests code paths, grey-box mixes both.
5. Correct terms in interviews show you have real testing experience.
