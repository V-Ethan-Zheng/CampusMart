@US143
Feature: Free shipping and campus pickup

  Scenario: Standard shipping is free at the AUD 50 threshold
    Given a post-discount merchandise total of AUD 50.00 before delivery
    And the standard shipping fee is AUD 5.00
    When the shopper chooses standard shipping
    Then the delivery charge is AUD 0.00

  Scenario: Standard shipping costs the configured fee below the threshold
    Given a post-discount merchandise total of AUD 49.99 before delivery
    And the standard shipping fee is AUD 5.00
    When the shopper chooses standard shipping
    Then the delivery charge is AUD 5.00

  Scenario: Campus pickup is free below the shipping threshold
    Given a post-discount merchandise total of AUD 20.00 before delivery
    And the standard shipping fee is AUD 5.00
    When the shopper chooses campus pickup
    Then the delivery charge is AUD 0.00
