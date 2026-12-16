# Day 11: Test Data Generation

AI Test Engineer Course · Phase 2: AI for Manual Testing

📖 New word? Look it up in the [Glossary](../Glossary.md).

## Day at a glance

Tests are only as good as their data. Today you learn which kinds of data a test needs (valid, invalid, boundary, edge), how to generate realistic synthetic data with AI, and how to mask real data so it is safe to use. You will build datasets for three forms.

| Block | Time | What happens |
| --- | --- | --- |
| Concepts | 45 min | Data categories, synthetic data, masking, data for different test types, AI prompts for data |
| Hands-on lab | 90 min | Generate datasets for 3 forms, including edge cases |
| Recap and assignment | 15 min | Quiz review, assignment brief |

**Learning objectives.** After today you can:

1. Plan test data by category for any form or API.
2. Generate realistic synthetic data with AI in CSV or JSON.
3. Ask AI for diverse data to avoid biased tests.
4. Mask real data safely.
5. Validate generated data against the rules it is meant to test.

**Before you start.** Days 3 and 10 done.

## At work: where today's skill is used

> 🏢 **At work.** You need 200 users to test a loyalty-points feature: new and old accounts, different countries, edge birthdays, people with zero points. Copying real customer data from production is quick but illegal in many places. Making realistic fake data, fast, is the skill for today.

## 1. Data categories

![Test data categories](../images/d11-data-categories.svg)

| Category | Purpose | Example for a mobile number field (10 digits, starts 6-9) |
| --- | --- | --- |
| Valid | Normal successful flows | 9876543210 |
| Invalid | Rejection and error messages | 5876543210, 98765abcde |
| Boundary | Edges of rules | 9 digits, 10 digits, 11 digits |
| Edge / special | Unusual but possible input | +91 prefix, spaces "98765 43210", leading zero, pasted with a newline |
| Empty and null | Missing data handling | "", only spaces |
| Security | Malicious input | `' OR '1'='1`, `<script>alert(1)</script>` |
| Volume | Large amounts | 10,000 rows in an upload |

A good dataset is a table where every row says **what it tests** and **what should happen**.

## 2. Synthetic data vs production data vs masked data

> 💡 **In plain words:** **synthetic** data is a film set: it looks like a real street, but nobody lives there. **Masked** data is a real photo with faces blurred. **Production** data is the real street with real people, which you must not use freely.

| Type | What it is | Pros | Cons |
| --- | --- | --- | --- |
| Synthetic | Generated from scratch, fake but realistic | Safe, any shape you need, any edge case | May miss real-world quirks |
| Production copy | Real customer data | Realistic | Privacy and legal risk; usually not allowed |
| Masked | Real data with sensitive values replaced | Realistic shape, safe if done well | Masking must be complete and consistent |

### Masking techniques

> 💡 **In plain words:** masking is like redacting a document with a black marker: the shape stays, so it is still useful for testing, but the private details are gone.

- **Substitution:** replace names with fake names from a list.
- **Shuffling:** swap values between rows (careful: may still reveal real values).
- **Partial masking:** `98xxxxxx10`, `XXXX-XXXX-XXXX-1234`.
- **Format-preserving:** replace a 10-digit number with another valid 10-digit number, so validations still pass.
- **Consistency:** the same real customer gets the same fake ID everywhere, so related records still link.

Never paste real data into AI to have it masked. Mask it first with approved tools or scripts.

## 3. Generating data with AI

```
ROLE: You are a QA engineer preparing test data.

CONTEXT: A sign-up form has these rules:
- Full name: 2 to 50 characters, letters, spaces, apostrophes and hyphens only.
- Email: valid format, max 100 characters.
- Mobile: 10 digits, first digit 6 to 9.
- Date of birth: user must be 18 or older on today's date.
- Password: 8 to 20 characters, at least 1 uppercase, 1 digit, 1 special character.

TASK: Generate 40 rows of test data: 10 valid, 20 invalid (at least 3 per field),
10 boundary or edge cases.

FORMAT: CSV with header: Row_ID,Full_Name,Email,Mobile,DOB,Password,Category,Field_Under_Test,What_It_Tests,Expected_Result
Dates as YYYY-MM-DD. Expected_Result is "Accept" or "Reject: <reason>".

CONSTRAINTS: All data fictional. Use example.com or example.in for emails.
Use names from many Indian and world languages, including long names,
names with apostrophes (O'Brien), hyphens (Anne-Marie) and single names.
In each invalid row, only ONE field is invalid; all others valid.
```

The last constraint is important: if two fields are invalid in the same row, you cannot tell which one caused the rejection.

### Common AI data mistakes, and how to catch them

- Rows labelled "valid" that break a rule (a 9-digit mobile marked valid). Check every row against the rules.
- Dates calculated wrongly ("18 years old today" that is actually 17). Recalculate boundary dates yourself.
- Lengths wrong ("50-character name" that has 47). Check with Excel `=LEN(B2)`.
- Repetitive data (the same 5 names). Ask for diversity explicitly.

Excel formulas help validate quickly:

| Check | Formula |
| --- | --- |
| Length of name | `=LEN(B2)` |
| Mobile is 10 digits | `=AND(LEN(D2)=10, ISNUMBER(--D2))` |
| First digit 6-9 | `=AND(--LEFT(D2,1)>=6, --LEFT(D2,1)<=9)` |
| Age today | `=DATEDIF(E2, TODAY(), "Y")` |

## 4. Hands-on lab: datasets for 3 forms (90 min)

### Form 1: Sign-up (30 min)

Use the prompt above. Validate every row with the Excel formulas. Fix or replace wrong rows.

### Form 2: Address form (30 min)

Rules: house/flat (1 to 60 characters), street (required), city (required), state (dropdown of Indian states), PIN code (6 digits, cannot start with 0). Generate 30 rows with AI, including edge cases: very long addresses, Hindi or Tamil characters, PIN codes with spaces, state not matching PIN.

### Form 3: Sauce Demo checkout (30 min)

Fields: first name, last name, postal code (all required). Generate 20 rows. Then run 5 rows manually on https://www.saucedemo.com and record which are accepted. Does the site accept a postal code of "abc"? What does that tell you about its validation?

## 5. Assignment (due before Day 12)

1. Finish all three datasets with a `What_It_Tests` and `Expected_Result` column for every row.
2. Write a masking plan for a customer table with columns: name, email, mobile, Aadhaar (last 4 digits only should be kept), address, order total. Say which technique you use for each column and why.
3. Generate a JSON dataset of 10 products (id, name, price, stock, category) including edge cases: price 0, negative stock, a 200-character name.

## 6. Quiz

<details><summary>1. Why should only one field be invalid in each invalid row?</summary>

So you know exactly which field caused the rejection and can check its specific error message.

</details>

<details><summary>2. What is synthetic test data?</summary>

Fictional data generated to look realistic, with no link to real people.

</details>

<details><summary>3. Name three masking techniques.</summary>

Any three of: substitution, shuffling, partial masking, format-preserving masking, nulling out.

</details>

<details><summary>4. Why is "consistency" important in masking?</summary>

The same real value must map to the same fake value everywhere, so relationships between tables (customer to orders) still work.

</details>

<details><summary>5. How do you check AI-generated data is correct?</summary>

Validate each row against the rules, for example with Excel formulas for length, format and age, and recalculate boundary values yourself.

</details>

<details><summary>6. Give two security test data examples for a name field.</summary>

`' OR '1'='1` (SQL injection) and `<script>alert(1)</script>` (cross-site scripting).

</details>

## 7. Interview questions with model answers

<details><summary>1. How do you manage test data in your projects?</summary>

I plan data by category (valid, invalid, boundary, edge, security), keep it in versioned files such as CSV or JSON, use synthetic or masked data only, and make tests create and clean up their own data where possible so they stay independent.

</details>

<details><summary>2. Can you use production data for testing?</summary>

Not directly, because of privacy laws and company policy. If production-like data is needed, it must be masked or anonymised consistently, with approval. Usually synthetic data is the better choice.

</details>

<details><summary>3. How do you use AI to generate test data?</summary>

I give the field rules, ask for categorised rows with what each row tests and its expected result, require one invalid field per row and diverse realistic values, and request CSV or JSON. Then I validate every row, because AI often mislabels boundaries and dates.

</details>

## 8. Recap

1. Plan data by category: valid, invalid, boundary, edge, empty, security, volume.
2. Prefer synthetic data; mask real data before any use.
3. One invalid field per row; every row states what it tests.
4. Ask AI for diverse data to avoid biased tests.
5. Validate AI data with formulas; it often gets boundaries and dates wrong.
