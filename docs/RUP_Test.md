# LeaveBetter Test Document

## 1. Purpose and scope
This document describes how LeaveBetter is tested, which test cases exist, and what the results were at the end of the Elaboration phase. Tests are traceable to the use cases UC01, UC03, UC05, UC07 and UC09 (see the SRS and the use-case documents).

Out of scope this semester: cost estimation, load tests, a third test level, metrics and CI.

## 2. Test strategy
Tests run on three levels. Each use case has one Gherkin file, so basic flow and alternative flows (A1, A2, ...) become scenarios and the use-case text and the tests stay in sync.

| Level | What it tests | Tool | Where |
| --- | --- | --- | --- |
| Backend unit / API tests | Django models, serializers and REST endpoints | Django `TestCase`, DRF test client | `src/backend/accounts/tests`, `src/backend/needs/tests` |
| Acceptance tests (BDD) | Use-case scenarios written in Gherkin | `behave` | `features/*.feature`, `features/steps/` |
| UI tests in a real browser | UC01 and UC03 through the React front end | `behave` + Selenium (Chrome) | `features/UC01_submit_aid_need.feature`, `features/UC03_geotag_location.feature` |

## 3. Test environment
- **Backend:** Django, SQLite test database created automatically for each run.
- **Front end:** React dev server on `localhost:3000`, backend on `localhost:5000`.
- **Browser:** Google Chrome with Selenium (driver managed by Selenium).
- **Test data:** one Reporter account (`reporter`) and three small fixture files in `features/fixtures/` (`proof.jpg`, `doc.pdf`, `virus.exe`).
- **UC03:** the geocoding service (Nominatim) is replaced in the page by a fake, so results do not depend on the internet.

How to run each level:

- Backend: `python src/backend/manage.py test`
- BDD without a browser: `behave features/UC05_validate_need.feature`, `behave features/UC07_brows_needs_on_map.feature`, and `behave features/UC09_offer_aid_commitment.feature`
- Selenium: `behave -D browser=chrome features/UC01_submit_aid_need.feature features/UC03_geotag_location.feature`

## 4. Test cases

### 4.1 Backend tests (45)

| File | Tests | Covers |
| --- | --- | --- |
| `accounts/tests/test_auth.py` | 5 | Registration, login, current-user endpoint |
| `needs/tests/test_needs.py` | 16 | Creating, listing and validating aid needs (coordinates, required fields) |
| `needs/tests/test_evidence.py` | 8 | Evidence upload: allowed types (JPG, PNG, PDF), 5 MB limit |
| `needs/tests/test_moderation.py` | 7 | Moderator approval and rejection, status changes |
| `needs/tests/test_commitment.py` | 9 | Volunteer commitments to a need |

### 4.2 Acceptance scenarios (behave)

| Use case | Feature file | Scenarios | Notes |
| --- | --- | --- | --- |
| UC01 Submit aid need | `UC01_submit_aid_need.feature` | Basic flow (2 examples), A1 to A4 | Browser test (see 4.3) |
| UC03 Geotag location | `UC03_geotag_location.feature` | 12 (with examples) | Browser test with mocked geocoding (see 4.4) |
| UC05 Validate need | `UC05_validate_need.feature` | 5 | TODO: result |
| UC07 Browse needs on map | `UC07_browse_needs_on_map.feature` | 12 | TODO: result |
| UC09 Offer aid commitment | `UC09_offer_aid_commitment.feature` | 10 | TODO: result |

### 4.3 Selenium test cases for UC01

| ID | Scenario | Steps (short) | Expected result |
| --- | --- | --- | --- |
| TC-UC01-1 | Basic flow, "Broken water pump" | Log in, open form, fill title, description, category Water, urgency Critical, attach `proof.jpg`, pick location on map, submit | "Need submitted!" and "awaiting moderation"; the need shows on My Needs with title and urgency |
| TC-UC01-2 | Basic flow, "School supplies" | Same with category Education, urgency Low, `doc.pdf` | Same as above |
| TC-UC01-3 | A1 Required field missing | Leave description empty, submit | Browser shows a validation message; nothing saved; after filling the description the need is saved |
| TC-UC01-4 | A2 Evidence not accepted | Attach `virus.exe`, submit, then replace with `proof.jpg` | Message "Only JPG, PNG, and PDF files are accepted"; after the replacement the need is saved |
| TC-UC01-5 | A3 Location missing | Fill the form but pick no location, submit | "Please pick a location on the map."; nothing saved |
| TC-UC01-6 | A4 Reporter cancels | Fill description, cancel | Form closes without saving (skipped, see section 6) |

### 4.4 Selenium test cases for UC03

| ID | Scenario | Expected result |
| --- | --- | --- |
| TC-UC03-1 | Basic flow: search an address (2 examples) | Pin appears at the resolved coordinates with the resolved address; confirming returns to the report form |
| TC-UC03-2 | Basic flow: drop the pin on the map | Pin appears near the clicked coordinates (tolerance 0.5 degrees) with the address from the geocoder |
| TC-UC03-3 | A1 Address not found, then adjust the pin | "Address not found" message; no coordinates saved; manual pin then works |
| TC-UC03-4 | A1 Address not found, then another search | Second search shows the pin |
| TC-UC03-5 | A2 Geolocation denied | Search bar and map stay available; manual pin works |
| TC-UC03-6 | A2 Geocoding service unreachable | "Search failed" message; manual pin works and can be confirmed |
| TC-UC03-7 | A2 Service unreachable and no location given | Submit shows "Please pick a location on the map."; nothing saved |
| TC-UC03-8 | A3 Cancel location selection, A3 cancel report form, invalid coordinates (2 examples) | Skipped (see section 6) |

## 5. Test results
- **Backend tests:** 45 run, 45 passed, 0 failed (`manage.py test`, 9 Dec 2026).
- **Selenium UC01:** 6 scenarios, 5 passed, 1 skipped (A4), 0 failed; 61 steps passed, run time about 28 s.
- **Selenium UC03:** 12 scenarios, 8 passed, 4 skipped, 0 failed; 81 steps passed, run time about 17 s.
- **UC05, UC07, UC09:** TODO: add the numbers.
- **Evidence:** [Screencast Selenium](https://youtu.be/gFIc05695K8), [Features in Git](../features).

## 6. Known gaps and limitations
- **A4 (cancel) in UC01:** skipped, because the report form has no Cancel button yet.
- **UC03 cancel scenarios (2):** skipped, because the location picker and the form have no Cancel button.
- **UC03 invalid coordinates (2 examples):** skipped, because the map cannot produce invalid coordinates; the backend tests cover latitude and longitude limits (four tests in `test_needs.py`).
- **"Aid need not visible on the public map"** (UC01 basic flow): not automated in Selenium, because the map requires login and the reporter sees their own pending needs. TODO: name the backend test that covers this, or remove this sentence if none does.
- Selenium tests need the backend and front end running and the test user created beforehand.
- UC03 picks a point by clicking a computed pixel, so the pin is within about 0.5 degrees of the requested coordinates.

## 7. Traceability

| Use case | Backend tests | BDD scenarios | UI tests |
| --- | --- | --- | --- |
| UC01 | `test_needs.py`, `test_evidence.py` | UC01 (6) | TC-UC01-1 to 6 |
| UC03 | `test_needs.py` (coordinate limits) | UC03 (12) | TC-UC03-1 to 8 |
| UC05 | `test_moderation.py` | UC05 (5) | not automated |
| UC07 | TODO | UC07 (12) | not automated |
| UC09 | `test_commitment.py` | UC09 (10) | not automated |