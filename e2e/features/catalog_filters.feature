Feature: Find products in the sample catalog
  Background:
    Given I open the product catalog

  Scenario: Search for part of a description regardless of case or surrounding spaces
    When I enter "  ID cOpP  " in the description search
    And I apply the filters
    Then I see exactly these products
      | Product                         |
      | 12 AWG THHN Copper Wire - Black |

  Scenario: Browse one category
    When I choose the "Boxes and Enclosures" category
    And I apply the filters
    Then I see exactly these products
      | Product                         |
      | 4-inch Square Junction Box      |
      | Box Layout Template             |
      | Portable Site Storage Enclosure |
      | Weatherproof Single-Gang Box    |

  Scenario: Require every selected tag
    When I select the "Electrical" tag
    And I select the "Bulk Pack" tag
    And I apply the filters
    Then I see exactly these products
      | Product                         |
      | 12 AWG THHN Copper Wire - Black |
      | 4-inch Square Junction Box      |

  Scenario: Combine a description, a category, and multiple tags
    When I enter "junction" in the description search
    And I choose the "Boxes and Enclosures" category
    And I select the "Prefab Ready" tag
    And I select the "Electrical" tag
    And I apply the filters
    Then I see exactly these products
      | Product                    |
      | 4-inch Square Junction Box |
