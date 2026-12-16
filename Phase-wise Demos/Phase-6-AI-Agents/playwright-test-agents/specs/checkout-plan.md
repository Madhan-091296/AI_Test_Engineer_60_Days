# Sauce Demo checkout: test plan

> **Example planner output for teaching.** Written in the format the planner agent saves (numbered groups, seed, numbered scenarios with steps and expected results). Your own planner run will word things differently: review it like any AI output before generating tests.

**Story:** [US-12 Check out the cart](../stories/US-12-checkout.md)
**Application:** https://www.saucedemo.com
**Starting state:** every scenario starts fresh from the seed: logged in as standard_user on the Products page, cart empty.

## 1. Checkout happy path

**Seed:** `tests/seed.spec.ts`

### 1.1 Complete a purchase with one item

**Steps:**
1. Click "Add to cart" on "Sauce Labs Backpack"
2. Click the cart icon
3. Click "Checkout"
4. Fill First Name "Asha", Last Name "Rao", Zip/Postal Code "560001"
5. Click "Continue"
6. Click "Finish"

**Expected:**
- The page shows "Thank you for your order!"
- The cart badge is not shown

### 1.2 Overview shows correct totals

**Steps:**
1. Add "Sauce Labs Backpack" ($29.99) and "Sauce Labs Bike Light" ($9.99) to the cart
2. Open the cart, click "Checkout", fill valid details, click "Continue"

**Expected:**
- "Item total: $39.98", "Tax: $3.20", "Total: $43.18"

## 2. Required fields

**Seed:** `tests/seed.spec.ts`

### 2.1 Postal code is required

**Steps:**
1. Add "Sauce Labs Backpack" to the cart, open the cart, click "Checkout"
2. Fill First Name "Asha" and Last Name "Rao", leave Zip/Postal Code empty
3. Click "Continue"

**Expected:**
- The error "Error: Postal Code is required" is shown
- The user stays on the checkout information page

### 2.2 First name is required (and checked first)

**Steps:**
1. Add an item, open the cart, click "Checkout"
2. Leave all fields empty and click "Continue"

**Expected:**
- The error "Error: First Name is required" is shown

## 3. Navigation

**Seed:** `tests/seed.spec.ts`

### 3.1 Cancel on the overview returns to Products

**Steps:**
1. Add "Sauce Labs Backpack", open the cart, click "Checkout", fill valid details, click "Continue"
2. Click "Cancel"

**Expected:**
- The Products page is shown
- The cart badge still shows 1 (no order was placed)

## Review notes (added by the tester)

- Covered: all 5 acceptance criteria. Not covered on purpose: payment (the product has none).
- Questions for the product owner: should spaces-only names be rejected? Is the 8% tax rounded per item or on the total?
