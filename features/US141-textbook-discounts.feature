@US141
Feature: Textbook discounts by shopper role

  Scenario: A student receives a ten percent textbook discount
    Given a student shopping for a textbook priced at AUD 100.00
    When the shopper's role discount is applied
    Then the item costs AUD 90.00

  Scenario: A staff member receives a twelve percent textbook discount
    Given a staff member shopping for a textbook priced at AUD 100.00
    When the shopper's role discount is applied
    Then the item costs AUD 88.00

  Scenario: A dual-role shopper receives the higher textbook discount once
    Given a student and staff member shopping for a textbook priced at AUD 100.00
    When the shopper's role discount is applied
    Then the item costs AUD 88.00

  Scenario: A textbook role discount leaves a non-textbook price unchanged
    Given a student shopping for a stationery item priced at AUD 100.00
    When the shopper's role discount is applied
    Then the item costs AUD 100.00
