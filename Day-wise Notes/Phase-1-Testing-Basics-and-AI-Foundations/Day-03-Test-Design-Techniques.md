# Day 3: Test Design Techniques

AI Test Engineer Course · Phase 1: Testing Basics and AI Foundations

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

You cannot test every input, so you need a method to choose the few inputs that find the most bugs. Today you learn the five techniques that every tester uses and every interviewer asks about. Later, when AI generates test cases for you (Day 10), these techniques are how you check whether the AI did a good job.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Equivalence partitioning, boundary value analysis, decision tables, state transition, error guessing |
| Hands-on lab | 90 min | Design tests by hand for a login form and a booking form |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Split inputs into equivalence classes and pick one value from each.
2. Find boundary values (2-value and 3-value methods).
3. Build a decision table for rules with several conditions.
4. Draw a state transition diagram and derive tests from it.
5. Use error guessing to add tests that the formal techniques miss.

**Before you start.** Days 1 and 2 are done.

## At work: where today's skill is used

> 🏢 **At work.** A travel site has an age field for child tickets: ages 2 to 11 get a discount. You have 15 minutes before the developer's demo. You cannot test every age from 0 to 120, so you pick a handful that catch nearly every real bug: 1, 2, 11, 12, plus a letter and an empty box. The techniques today tell you which handful, and why.

## 1. Equivalence partitioning (EP)

> 💡 **In plain words:** a bakery tasting one biscuit from each tray instead of every biscuit. If one biscuit from a tray is fine, the rest of that tray probably is too. Each tray is a **partition**.

Divide the inputs into groups (partitions) where the system should behave the same way. Test one value from each group: if one value works, the others in that group probably do too.

**Example:** an age field accepts 18 to 60.

| Partition | Range | Valid? | Test value |
| --- | --- | --- | --- |
| Below range | 17 and less | Invalid | 10 |
| In range | 18 to 60 | Valid | 35 |
| Above range | 61 and more | Invalid | 75 |
| Not a number | letters, symbols | Invalid | "abc" |
| Empty | no value | Invalid | "" |

Five tests cover what would otherwise be thousands.

## 2. Boundary value analysis (BVA)

![Boundary values on a number line](../images/d03-boundary-values.svg)

> 💡 **In plain words:** mistakes hide at the edges. A ride says "minimum height 120 cm": the dangerous cases are 119, 120 and 121 cm, not 150 cm. Developers often write `>` where they meant `>=`.

Bugs gather at the edges, because developers mix up `<` and `<=`. Test the values at and around each boundary.

**Example:** age 18 to 60.

- **2-value BVA:** each boundary and the value just outside it: 17, 18, 60, 61.
- **3-value BVA:** the boundary and both neighbours: 17, 18, 19, 59, 60, 61.

Use EP and BVA together: EP picks the groups, BVA tests their edges.

**Example for text length:** a username must be 5 to 15 characters. Test lengths 4, 5, 15, 16 (and 0 for empty).

## 3. Decision table testing

> 💡 **In plain words:** a decision table is a restaurant combo menu: burger yes/no, fries yes/no, drink yes/no. Listing every combination makes sure you never forget "burger and drink but no fries".

Use a decision table when the output depends on a combination of conditions. Each column is a rule: one combination and its expected result.

**Example:** a store gives free shipping if the customer is a member OR the order is over Rs 999. Members with a coupon also get 10% off.

| Conditions / Actions | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Member? | Y | Y | Y | Y | N | N | N | N |
| Order over Rs 999? | Y | Y | N | N | Y | Y | N | N |
| Has coupon? | Y | N | Y | N | Y | N | Y | N |
| **Free shipping** | Y | Y | Y | Y | Y | Y | N | N |
| **10% off** | Y | N | Y | N | N | N | N | N |

Three yes/no conditions give 2 × 2 × 2 = 8 rules and 8 tests. Decision tables expose missing rules. Look at R5 and R7: a **non-member with a coupon**. The requirement only says what a coupon does for members, so the "N" in those cells is a guess. Does the coupon give a non-member nothing, 10% off, or an error? Writing the table forced the question; ask the product owner before writing the tests.

## 4. State transition testing

![Lockout state transitions](../images/d03-lockout-states.svg)

> 💡 **In plain words:** think of a traffic light, or a parcel: ordered → packed → shipped → delivered. You test the allowed moves, and also the forbidden ones (can a delivered parcel go back to "packed"?).

Use it when the system has states and events move it between them. Examples: an order (placed, paid, shipped, delivered, cancelled) or a login with lockout.

**Example:** an account locks after 3 wrong passwords.

```
[Active, 0 fails] --wrong--> [1 fail] --wrong--> [2 fails] --wrong--> [Locked]
       ^                         |                   |
       |---------correct---------+-------correct-----+
[Locked] --admin unlock--> [Active, 0 fails]
```

Tests come from the transitions:

| # | Start state | Event | Expected end state |
| --- | --- | --- | --- |
| 1 | 0 fails | Correct password | Logged in |
| 2 | 0 fails | Wrong password | 1 fail |
| 3 | 2 fails | Correct password | Logged in, counter reset to 0 |
| 4 | 2 fails | Wrong password | Locked |
| 5 | Locked | Correct password | Still locked (invalid transition) |
| 6 | Locked | Admin unlock | Active, 0 fails |

Always test **invalid transitions** too (test 5): events that should not change the state. For example, a cancelled order should not move to shipped.

## 5. Error guessing

> 💡 **In plain words:** experience-based guessing, like an old mechanic who hears a noise and says "check the belt first". Testers learn where software usually breaks: empty fields, special characters, double clicks, the 31st of the month.

Use your experience to guess where bugs hide. It is not random: it comes from a checklist of common mistakes.

- Empty, null, spaces only, leading and trailing spaces.
- Very long input, special characters (`' " < > & ;`), emoji, other languages.
- Zero, negative numbers, decimals, very large numbers.
- Double click on submit, back button after submit, refresh during payment.
- Two tabs changing the same data, session timeout in the middle of a flow.
- Dates: 29 February, 31 April, time zones, the end of the year.

## 6. Which technique when?

![Which technique when](../images/d03-which-technique.svg)

| Situation | Technique |
| --- | --- |
| A field with a range or groups of values | EP + BVA |
| Rules that combine several conditions | Decision table |
| An object that moves through statuses | State transition |
| Any feature, after the above | Error guessing |

## 7. Hands-on lab: design tests by hand (90 min)

Do not use AI today. You will compare your work with AI output on Day 10.

### Part A: Login form (40 min)

Requirements:

- Username: 5 to 15 characters, letters and digits only.
- Password: 8 to 20 characters, at least one digit and one capital letter.
- After 3 wrong passwords in a row, the account locks for 15 minutes.
- "Remember me" keeps the user logged in for 7 days.

Produce:

1. An EP table for username and for password.
2. BVA values for both lengths.
3. A state transition diagram and table for the lockout.
4. 10 error-guessing tests.

### Part B: Hotel booking form (50 min)

Requirements:

- Check-in date: today or up to 365 days ahead.
- Nights: 1 to 30.
- Guests: 1 to 4 per room.
- Price rules: weekend nights cost 20% more; stays of 7 nights or more get 10% off; members get an extra 5% off.
- Booking states: Draft → Confirmed → Checked-in → Checked-out; Draft or Confirmed can be Cancelled.

Produce:

1. EP and BVA for check-in date, nights and guests.
2. A decision table for the price rules (weekend, 7+ nights, member).
3. A state transition table including at least 3 invalid transitions.
4. A list of all your tests with an ID, technique used, input and expected result.

## 8. Assignment (due before Day 4)

1. Finish Part B with at least 30 test cases in total.
2. For an ATM withdrawal (amount in multiples of 100, minimum 100, maximum 20,000 per day, balance check, card PIN with 3 attempts), write EP, BVA, a decision table and a state transition table.
3. Write 3 questions you would ask the product owner about gaps you found.

## 9. Quiz

<details><summary>1. A field accepts 1 to 100. Give the 3-value boundary values.</summary>

0, 1, 2, 99, 100, 101.

</details>

<details><summary>2. Why do we test boundaries specifically?</summary>

Developers often use the wrong comparison operator (`<` instead of `<=`), so defects cluster at the edges of ranges.

</details>

<details><summary>3. How many rules does a full decision table with 4 yes/no conditions have?</summary>

2 to the power 4 = 16 rules.

</details>

<details><summary>4. What is an invalid transition? Give an example.</summary>

An event that should not be allowed in the current state. Example: trying to ship an order that was cancelled; it should stay cancelled and show an error.

</details>

<details><summary>5. A discount applies to ages 0-12 (child), 13-59 (adult), 60+ (senior). What are the partitions?</summary>

Negative (invalid), 0-12, 13-59, 60 and above, plus non-numeric and empty (invalid). Test one value from each.

</details>

<details><summary>6. Which technique fits "a user's subscription can be Trial, Active, Paused or Expired"?</summary>

State transition testing.

</details>

<details><summary>7. Is error guessing a formal technique?</summary>

No. It is experience-based. It complements formal techniques by targeting common mistakes they do not cover.

</details>

<details><summary>8. A password must be 8 to 20 characters. What lengths do you test with 2-value BVA?</summary>

7, 8, 20 and 21.

</details>

## 10. Interview questions with model answers

<details><summary>1. Explain equivalence partitioning and boundary value analysis with an example.</summary>

EP divides inputs into groups that behave the same, and tests one value from each. BVA tests the edges of those groups. For an age field of 18 to 60: EP gives below (10), valid (35), above (75); BVA adds 17, 18, 60 and 61. Together they give few tests with high bug-finding power.

</details>

<details><summary>2. When would you use a decision table?</summary>

When the result depends on combinations of conditions, like discounts, insurance premiums or access rules. It makes sure every combination is tested and exposes combinations the requirement forgot.

</details>

<details><summary>3. How would you test a login page?</summary>

Valid login; invalid username and password (EP); length boundaries (BVA); lockout after N attempts (state transition); empty fields, spaces, SQL injection strings, case sensitivity, copy-paste of the password (error guessing); remember me, logout, back button after logout, session timeout; plus security (password masked, HTTPS) and usability (error messages, keyboard).

</details>

<details><summary>4. What is the difference between EP and BVA?</summary>

EP picks a representative from each group of inputs. BVA focuses on the values at the edges between groups. BVA is usually applied after EP.

</details>

<details><summary>5. How do you decide how many test cases are enough?</summary>

By risk and coverage: every requirement covered, every partition and boundary covered, every decision rule and state transition covered, and more depth on high-risk features. Then use exit criteria agreed in the test plan.

</details>

## 11. Recap

1. EP: one value per group of inputs that behave the same.
2. BVA: test at and around each edge; this is where bugs gather.
3. Decision tables: one test per combination of conditions; they expose missing rules.
4. State transitions: test valid moves and invalid ones.
5. Error guessing adds the experienced tester's checklist on top.
