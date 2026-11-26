Feature: Megazord Energy Calculation (Discounts and Shipping)

  Scenario: VIP customer from the South region requests heavy equipment
    Given the customer is of type "vip"
    And the mission is in the "south" region
    When the Megazord calculates the cost of a mission worth 100
    Then the final energy cost should be 115
