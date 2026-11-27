Feature: Eventual Consistency with SAGA

  Scenario: Inventory failure must trigger payment refund
    Given a customer wants to place an order of amount "100.00"
    When the orchestrator attempts to process the full order
    Then the final status should be "CANCELLED_WITH_REFUND"
