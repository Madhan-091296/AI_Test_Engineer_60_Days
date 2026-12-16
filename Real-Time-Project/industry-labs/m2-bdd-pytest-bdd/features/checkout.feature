@checkout
Feature: Checkout
  As a customer
  I want to pay in the way that suits me
  So that I can complete my order

  Background:
    Given I am logged in as a new customer

  @smoke
  Scenario: Paying by UPI places the order
    Given my cart has 1 "Clean Code"
    When I check out with this address:
      | full_name | Asha Rao                |
      | phone     | 9876543210              |
      | address   | 12 MG Road, Indiranagar |
      | city      | Bengaluru               |
      | state     | Karnataka               |
      | pin       | 560001                  |
    And I pay by UPI with "asha@okbank"
    Then I see my order confirmation
    And the order total is "Rs 599.00"

  Scenario: Cash on delivery is refused from Rs 5,000 (REQ-CHK-02)
    Given my cart has 1 "Noise Cancelling Headphones"
    When I check out with my usual address
    And I pay by cash on delivery
    Then I see the error "Cash on delivery is only for orders under Rs 5,000." for "payment_method"

  Scenario Outline: Wrong delivery details are refused
    Given my cart has 1 "Clean Code"
    When I check out with my usual address but <field> "<value>"
    And I pay by UPI with "asha@okbank"
    Then I see the error "<message>" for "<field>"

    Examples:
      | field | value      | message                                                     |
      | pin   | 012345     | PIN code must be 6 digits and cannot start with 0.          |
      | pin   | 56001      | PIN code must be 6 digits and cannot start with 0.          |
      | phone | 5876543210 | Enter a 10-digit mobile number starting with 6, 7, 8 or 9. |
