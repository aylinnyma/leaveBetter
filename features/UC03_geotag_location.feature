#delete for cucumber test
@selenium
Feature: UC3 Geotag location on map
  As a Reporter
  I want to specify the exact location of an aid need on a map
  So that the need can be shown to Volunteers at the right place

  Background:
    Given the Reporter is registered and logged in
    And the Reporter has opened the report form

  @uc3-feature
  Scenario Outline: Basic flow - find the location by searching an address
    Given the geocoding service resolves the address "<address>" to latitude <lat>, longitude <lon> and the address "<resolved>"
    When the Reporter opens the location picker
    Then the location picker shows an address search bar and an interactive map
    When the Reporter searches for the address "<address>"
    Then the system displays the pin at latitude <lat> and longitude <lon> with the address "<resolved>"
    When the Reporter confirms the location
    Then the coordinates latitude <lat> and longitude <lon> are saved for the report
    And control returns to the report submission of UC1

    Examples: Addresses
      | address                    | lat   | lon    | resolved                          |
      | Main Street 1, Springfield | 39.80 | -89.64 | Main Street 1, Springfield, USA   |
      | Market Square 5, Oldtown   | 51.50 | -0.12  | Market Square 5, Oldtown, UK      |

  @uc3-feature
  Scenario: Basic flow - find the location by dropping the pin on the map
    Given the geocoding service resolves the address "Main Street 1, Springfield" to latitude 39.80, longitude -89.64 and the address "Main Street 1, Springfield, USA"
    When the Reporter opens the location picker
    And the Reporter drops the pin at latitude 39.80 and longitude -89.64
    Then the system displays the pin at latitude 39.80 and longitude -89.64 with the address "Main Street 1, Springfield, USA"
    When the Reporter confirms the location
    Then the coordinates latitude 39.80 and longitude -89.64 are saved for the report
    And control returns to the report submission of UC1

  @uc3-feature
  Scenario: A1 - Address not found, then the pin is adjusted manually
    Given the geocoding service has no result for the address "Nowhere Street 99"
    And the geocoding service resolves the address "Main Street 1, Springfield" to latitude 39.80, longitude -89.64 and the address "Main Street 1, Springfield, USA"
    When the Reporter opens the location picker
    And the Reporter searches for the address "Nowhere Street 99"
    Then the system informs the Reporter that the address could not be resolved and prompts them to adjust the pin manually
    And no coordinates are saved
    When the Reporter drops the pin at latitude 39.80 and longitude -89.64
    Then the system displays the pin at latitude 39.80 and longitude -89.64 with the address "Main Street 1, Springfield, USA"
    When the Reporter confirms the location
    Then the coordinates latitude 39.80 and longitude -89.64 are saved for the report

  @uc3-feature
  Scenario: A1 - Address not found, then another search query
    Given the geocoding service has no result for the address "Nowhere Street 99"
    And the geocoding service resolves the address "Main Street 1, Springfield" to latitude 39.80, longitude -89.64 and the address "Main Street 1, Springfield, USA"
    When the Reporter opens the location picker
    And the Reporter searches for the address "Nowhere Street 99"
    Then the system informs the Reporter that the address could not be resolved and prompts them to adjust the pin manually
    When the Reporter searches for the address "Main Street 1, Springfield"
    Then the system displays the pin at latitude 39.80 and longitude -89.64 with the address "Main Street 1, Springfield, USA"
    When the Reporter confirms the location
    Then the coordinates latitude 39.80 and longitude -89.64 are saved for the report

  @uc3-feature
  Scenario: A2 - Browser geolocation denied, the Reporter places the pin manually
    Given browser geolocation access is denied
    And the geocoding service resolves the address "Main Street 1, Springfield" to latitude 39.80, longitude -89.64 and the address "Main Street 1, Springfield, USA"
    When the Reporter opens the location picker
    Then the system falls back to manual pin placement and address input
    When the Reporter drops the pin at latitude 39.80 and longitude -89.64
    Then the system displays the pin at latitude 39.80 and longitude -89.64 with the address "Main Street 1, Springfield, USA"
    When the Reporter confirms the location
    Then the coordinates latitude 39.80 and longitude -89.64 are saved for the report

  @uc3-feature
  Scenario: A2 - Geocoding service unreachable, the Reporter places the pin manually
    Given the geocoding service is unreachable
    When the Reporter opens the location picker
    And the Reporter searches for the address "Main Street 1, Springfield"
    Then the system falls back to manual pin placement and address input
    When the Reporter drops the pin at latitude 39.80 and longitude -89.64
    And the Reporter confirms the location
    Then the coordinates latitude 39.80 and longitude -89.64 are saved for the report

  @uc3-feature
  Scenario: A2 - Geocoding service unreachable and no valid location is provided
    Given the geocoding service is unreachable
    When the Reporter opens the location picker
    And the Reporter searches for the address "Main Street 1, Springfield"
    Then the system falls back to manual pin placement and address input
    When the Reporter confirms the location
    Then the Reporter is informed that the location could not be determined
    And no coordinates are saved
    And no aid need is saved

  @uc3-feature @skip
  Scenario: A3 - Reporter cancels the location selection
    Given the geocoding service resolves the address "Main Street 1, Springfield" to latitude 39.80, longitude -89.64 and the address "Main Street 1, Springfield, USA"
    When the Reporter opens the location picker
    And the Reporter drops the pin at latitude 39.80 and longitude -89.64
    And the Reporter cancels the location selection
    Then no coordinates are saved

  @uc3-feature @skip
  Scenario: A3 - Reporter cancels the whole report form
    Given the geocoding service resolves the address "Main Street 1, Springfield" to latitude 39.80, longitude -89.64 and the address "Main Street 1, Springfield, USA"
    When the Reporter opens the location picker
    And the Reporter drops the pin at latitude 39.80 and longitude -89.64
    And the Reporter cancels the report form while choosing the location
    Then no coordinates are saved
    And the report form is closed

  # Special requirement "Data Integrity": only valid coordinates are accepted
  # (latitude between -90 and 90, longitude between -180 and 180).
  # Skipped in Selenium: the map cannot produce invalid coordinates (covered by backend tests)
  @uc3-feature @skip
  Scenario Outline: Special requirement - invalid coordinates are rejected
    When the Reporter opens the location picker
    And the Reporter drops the pin at latitude <lat> and longitude <lon>
    Then the position is rejected as invalid coordinates
    And no coordinates are saved

    Examples: Invalid positions
      | lat   | lon    |
      | 95.00 | 10.00  |
      | 45.00 | 190.00 |