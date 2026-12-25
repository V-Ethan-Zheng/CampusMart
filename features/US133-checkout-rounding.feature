@US133
Feature: Checkout rounding

  Scenario: A half-cent rounds up in the amount due
    Given the unrounded checkout total is AUD 24.995
    When the amount due is displayed
    Then the amount due is AUD 25.00

  Scenario: A half-cent rounds up when the retained cent is even
    Given the unrounded checkout total is AUD 24.985
    When the amount due is displayed
    Then the amount due is AUD 24.99

  Scenario: A fraction below half a cent rounds down
    Given the unrounded checkout total is AUD 24.994
    When the amount due is displayed
    Then the amount due is AUD 24.99

  Scenario: A bundle unit price may display three decimal places
    Given a bundle unit price of AUD 3.125
    When the bundle unit price is displayed
    Then the displayed bundle unit price is AUD 3.125
