Feature: UC9 Offer aid commitment
  As a Volunteer
  I want to offer an aid commitment for a verified need
  So that the Reporter knows I can help

  Background:
    Given the Volunteer is registered and logged in

  @uc9-feature
  Scenario Outline: Basic flow - offer help for a verified need
    Given the need "<description>" has the status "Verified"
    And the need "<description>" was submitted by another user
    And the Volunteer has opened the offer form for the need "<description>"
    When the Volunteer selects the contribution types "<contributions>"
    And the Volunteer enters the message "<message>"
    And the Volunteer enters the availability "Available weekends"
    And the Volunteer enters the contact details "ben@example.com"
    And the Volunteer submits the offer
    Then the aid commitment for the need "<description>" is saved
    And the aid commitment for the need "<description>" has the status "Offered"
    And the need "<description>" now has the status "In Progress"
    And the Reporter is notified about the new aid offer
    And the Volunteer sees the confirmation "Offer submitted"

    Examples: Offers
      | description              | contributions     | message                  | availability        | contact          |
      | Main well pump is broken | Volunteer time    | I can help on Saturday   | Available weekends  | ben@example.com  |
      | Notebooks and pens       | Materials, Skills | I can bring 30 notebooks | Evenings after 6 pm | anna@example.com |

  @uc9-feature
  Scenario: A1 - Required fields missing, then corrected
    Given the need "Roof damaged" has the status "Verified"
    And the need "Roof damaged" was submitted by another user
    And the Volunteer has opened the offer form for the need "Roof damaged"
    When the Volunteer submits the offer
    Then validation errors are shown next to the contribution type and availability fields
    And no aid commitment is saved
    When the Volunteer selects the contribution types "Skills"
    And the Volunteer enters the availability "Available weekends"
    And the Volunteer enters the contact details "ben@example.com"
    And the Volunteer submits the offer
    Then the aid commitment for the need "Roof damaged" is saved

  @uc9-feature
  Scenario Outline: A1 - Invalid contact details, then corrected
    Given the need "Roof damaged" has the status "Verified"
    And the need "Roof damaged" was submitted by another user
    And the Volunteer has opened the offer form for the need "Roof damaged"
    When the Volunteer selects the contribution types "Skills"
    And the Volunteer enters the availability "Available weekends"
    And the Volunteer enters the contact details "<invalid>"
    And the Volunteer submits the offer
    Then a validation error is shown next to the contact details field
    And no aid commitment is saved
    When the Volunteer enters the contact details "<valid>"
    And the Volunteer submits the offer
    Then the aid commitment for the need "Roof damaged" is saved

    Examples: Contact details
      | invalid | valid           |
      | abc     | ben@example.com |
      | 12      | +43 660 1234567 |

  @uc9-feature
  Scenario: A2 - Need is under review and the Volunteer confirms
    Given the need "Water pump broken" has the status "Verified"
    And the need "Water pump broken" was submitted by another user
    And the need "Water pump broken" carries the "Under review" marker
    When the Volunteer opens the offer form for the need "Water pump broken"
    Then the system shows a warning that the need is under review
    When the Volunteer confirms to proceed despite the warning
    Then the offer form is displayed
    When the Volunteer selects the contribution types "Volunteer time"
    And the Volunteer enters the availability "Available weekends"
    And the Volunteer enters the contact details "ben@example.com"
    And the Volunteer submits the offer
    Then the aid commitment for the need "Water pump broken" is saved

  @uc9-feature
  Scenario: A2 - Need is under review and the Volunteer declines
    Given the need "Water pump broken" has the status "Verified"
    And the need "Water pump broken" was submitted by another user
    And the need "Water pump broken" carries the "Under review" marker
    When the Volunteer opens the offer form for the need "Water pump broken"
    Then the system shows a warning that the need is under review
    When the Volunteer declines to proceed despite the warning
    Then no aid commitment is saved
    And the offer form is not opened

  @uc9-feature
  Scenario: A3 - Need is no longer available
    Given the need "School supplies" has the status "Verified"
    And the need "School supplies" was submitted by another user
    And the Volunteer has opened the offer form for the need "School supplies"
    And the need "School supplies" has been resolved in the meantime
    When the Volunteer selects the contribution types "Materials"
    And the Volunteer enters the availability "Available weekends"
    And the Volunteer enters the contact details "ben@example.com"
    And the Volunteer submits the offer
    Then the system informs the Volunteer that the need is no longer available
    And no aid commitment is saved
    And the Volunteer can return to the map to choose another need

  @uc9-feature
  Scenario: A4 - Volunteer cancels the offer form
    Given the need "School supplies" has the status "Verified"
    And the need "School supplies" was submitted by another user
    And the Volunteer has opened the offer form for the need "School supplies"
    When the Volunteer selects the contribution types "Skills"
    And the Volunteer cancels the offer form
    Then no aid commitment is saved
    And the Reporter is not notified
    And the offer form is closed

  @uc9-feature
  Scenario: Special requirement - Volunteer cannot offer help on their own need
    Given the need "My own request" has the status "Verified"
    And the need "My own request" was submitted by the Volunteer themselves
    When the Volunteer opens the offer form for the need "My own request"
    Then the system does not allow the offer
    And no aid commitment is saved

  @uc9-feature
  Scenario: Several Volunteers can offer help for the same need
    Given the need "Main well pump is broken" has the status "Verified"
    And the need "Main well pump is broken" was submitted by another user
    And another Volunteer has already offered help for the need "Main well pump is broken"
    And the Volunteer has opened the offer form for the need "Main well pump is broken"
    When the Volunteer selects the contribution types "Volunteer time"
    And the Volunteer enters the availability "Available weekends"
    And the Volunteer enters the contact details "ben@example.com"
    And the Volunteer submits the offer
    Then the aid commitment for the need "Main well pump is broken" is saved
    And the aid commitment for the need "Main well pump is broken" has the status "Offered"
    And the need "Main well pump is broken" has 2 aid commitments
    And the need "Main well pump is broken" now has the status "In Progress"

  @uc9-feature
  Scenario: Special requirement - Contact details are shared only with the Reporter
    Given the need "Roof damaged" has the status "Verified"
    And the need "Roof damaged" was submitted by another user
    And the Volunteer has opened the offer form for the need "Roof damaged"
    When the Volunteer selects the contribution types "Skills"
    And the Volunteer enters the availability "Available weekends"
    And the Volunteer enters the contact details "ben@example.com"
    And the Volunteer submits the offer
    Then the contact details are visible only to the Reporter of the need
    And the contact details are not exposed publicly