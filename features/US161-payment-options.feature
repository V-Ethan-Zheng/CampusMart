@US161
Feature: Checkout payment options

  Scenario: A non-staff shopper can use Pay Later at AUD 300
    Given a student at checkout with an amount due of AUD 300.00
    When the shopper views the payment options
    Then the available payment options are Card, PayPal and Pay Later

  Scenario: A non-staff shopper loses Pay Later above AUD 300
    Given a student at checkout with an amount due of AUD 300.01
    When the shopper views the payment options
    Then the available payment options are Card and PayPal

  Scenario: A staff member can use Pay Later above AUD 300
    Given a staff member at checkout with an amount due of AUD 450.00
    When the shopper views the payment options
    Then the available payment options are Card, PayPal and Pay Later

  Scenario: The staff exception applies to dual-role shoppers
    Given a student and staff member at checkout with an amount due of AUD 450.00
    When the shopper views the payment options
    Then the available payment options are Card, PayPal and Pay Later
