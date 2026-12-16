# 05 · AI tool comparison, done live (Day 5)

Run each question in a **new chat** in each tool. Ask question A twice in the same tool. Fill the table live in class; your results will differ from anyone else's, which is the point.

## Questions

- **A.** "List the boundary values for a postal code field that accepts 3 to 10 characters."
- **B.** "Write 10 test scenarios for the checkout of an e-commerce website."
- **C.** "Write a Selenium Python script to log in to https://www.saucedemo.com with standard_user / secret_sauce."
- **D.** "What changed in the latest Selenium release?"

## What to check

| Question | Check |
| --- | --- |
| A | Lengths 2, 3, 4, 9, 10, 11 (or 2, 3, 10, 11). Did any tool give wrong numbers? |
| A (twice) | Did the same tool give different answers? (non-determinism) |
| B | Generic, or specific to Sauce Demo? Anything invented (e.g. a payment step that Sauce Demo does not have)? |
| C | Uses `find_element(By.ID, ...)` (current) or `find_element_by_id` (removed in Selenium 4: outdated knowledge)? Does it run? |
| D | Confident details you cannot verify on https://www.selenium.dev? (possible hallucination or training cutoff) |

## Results table (fill in live)

| Question | Tool | Correct? | Invented anything? | Notes |
| --- | --- | --- | --- | --- |
| A | | | | |
| A (2nd run) | | | | |
| B | | | | |
| C | | | | |
| D | | | | |

## Typical findings to discuss

- Boundary values are usually right, but sometimes only 2-value BVA, or an off-by-one.
- Scenario lists are broad but generic, and often include features the site does not have.
- Code is often right in structure but may use old syntax or invented locators.
- Questions about recent releases show the training cutoff: AI may answer confidently and wrongly.

**Conclusion to write on the board:** AI is a fast junior colleague. Use it for drafts; verify everything.
