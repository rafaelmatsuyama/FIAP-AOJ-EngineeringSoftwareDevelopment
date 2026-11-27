Feature: Checkout Resilience

  Scenario: Anti-Fraud service is unstable and must fail fast
    Given the Anti-Fraud service is experiencing 10s latency
    When I attempt to process a payment of "USD 100.00"
    Then the system should respond in less than 1.0s
    And it should return status "MANUAL_REVIEW"
