@cart
Feature: FIRST10 coupon
  As a first-time customer
  I want 10% off my first order, up to Rs 200
  So that I am encouraged to place my first order

  Requirement REQ-CART-03: FIRST10 gives 10% off the subtotal, capped at Rs 200,
  and only on a customer's first order.

  Background:
    Given I am logged in as a new customer

  @smoke
  Scenario: A small first order gets the full 10%
    Given my cart has 1 "Wireless Mouse"
    When I apply the coupon "FIRST10"
    Then the discount is "- Rs 79.90"
    And the total is "Rs 719.10"

  Scenario Outline: The discount is 10% but never more than Rs 200
    Given my cart has <quantity> "<product>"
    When I apply the coupon "FIRST10"
    Then the discount is "<discount>"
    And the total is "<total>"

    Examples:
      | product             | quantity | discount    | total       |
      | Wireless Mouse      | 2        | - Rs 159.80 | Rs 1,438.20 |
      | Desk Lamp           | 1        | - Rs 129.90 | Rs 1,169.10 |
      | Mechanical Keyboard | 1        | - Rs 200.00 | Rs 3,299.00 |

  Scenario: An unknown coupon is refused
    Given my cart has 1 "Clean Code"
    When I apply the coupon "SAVE50"
    Then I see the coupon message "This coupon code does not exist."
    And the total is "Rs 599.00"

  Scenario: FIRST10 is only for the first order
    Given I have already placed an order
    And my cart has 1 "Clean Code"
    When I apply the coupon "FIRST10"
    Then I see the coupon message "FIRST10 is only for your first order."
