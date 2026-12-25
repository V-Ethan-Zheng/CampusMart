@US153
Feature: Loyalty points expiry

  Scenario: Points stay available before twelve months of inactivity
    Given a non-alumni member has 120 points and last used the account on 2025-02-10
    When the member checks the balance on 2026-02-09
    Then the member has 120 available points

  Scenario: Points expire at twelve months of inactivity
    Given a non-alumni member has 120 points and last used the account on 2025-02-10
    When the member checks the balance on 2026-02-10
    Then the member has 0 available points

  Scenario: Alumni keep their points after prolonged inactivity
    Given an alumni member has 120 points and last used the account on 2024-02-10
    When the member checks the balance on 2026-02-10
    Then the member has 120 available points
