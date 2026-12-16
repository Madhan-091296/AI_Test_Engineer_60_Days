@login
Feature: Login
  As a registered customer
  I want to log in safely
  So that only I can see my cart and orders

  @smoke
  Scenario: A registered customer logs in
    Given a registered customer
    When they log in with their password
    Then the header greets them with "Hi, Test"

  Scenario: A wrong password is refused
    Given a registered customer
    When they log in with the password "WrongPass1!"
    Then they see the login error "Email or password is incorrect."

  Scenario: A locked account cannot log in
    When "locked@shopeasy.test" logs in with the password "Passw0rd!"
    Then they see the login error "Your account is locked. Contact support."
