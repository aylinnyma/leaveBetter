import math
import re

from behave import given, when, then
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException

TOLERANCE = 0.5  # degrees; a pixel click on the map is not exact

# Replaces window.fetch for Nominatim calls only, so geocoding is deterministic
# and works without internet. All other requests (the app's /api calls) go through.
MOCK_JS = r"""
if (!window.__geoMock) {
  window.__geoMock = {addresses: {}, up: true};
  const realFetch = window.fetch.bind(window);
  window.fetch = function (url, opts) {
    const u = String(url);
    if (u.indexOf('nominatim.openstreetmap.org') === -1) return realFetch(url, opts);
    const m = window.__geoMock;
    if (!m.up) return Promise.reject(new TypeError('Failed to fetch'));
    const respond = (data) => Promise.resolve(new Response(JSON.stringify(data),
        {status: 200, headers: {'Content-Type': 'application/json'}}));
    const params = new URL(u).searchParams;
    if (u.indexOf('/search') !== -1) {
      const hit = m.addresses[params.get('q')];
      return respond(hit ? [{lat: String(hit.lat), lon: String(hit.lon),
                             display_name: hit.resolved}] : []);
    }
    if (u.indexOf('/reverse') !== -1) {
      const lat = parseFloat(params.get('lat')), lon = parseFloat(params.get('lon'));
      for (const h of Object.values(m.addresses)) {
        if (Math.abs(h.lat - lat) < 0.5 && Math.abs(h.lon - lon) < 0.5)
          return respond({display_name: h.resolved});
      }
      return respond({display_name: ''});
    }
    return realFetch(url, opts);
  };
}
"""
CLICK_JS = """
const el = document.querySelector('.leaflet-container');
const r = el.getBoundingClientRect();
el.dispatchEvent(new MouseEvent('click', {
  bubbles: true, cancelable: true, view: window,
  clientX: r.left + r.width / 2 + arguments[0],
  clientY: r.top + r.height / 2 + arguments[1]}));
"""

# ---------- helpers ----------

def _mock(context):
    context.browser.execute_script(MOCK_JS)


def _present(context, xpath):
    """True if the element exists right now (no 5 s implicit wait)."""
    b = context.browser
    b.implicitly_wait(0)
    try:
        return len(b.find_elements(By.XPATH, xpath)) > 0
    finally:
        b.implicitly_wait(5)

def _wait_present(context, xpath, timeout=3):
    """Waits up to `timeout` seconds for an element (no 5 s implicit wait)."""
    b = context.browser
    b.implicitly_wait(0)
    try:
        WebDriverWait(b, timeout).until(EC.presence_of_element_located((By.XPATH, xpath)))
        return True
    except TimeoutException:
        return False
    finally:
        b.implicitly_wait(5)

def _map(context):
    return WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".leaflet-container")))


def _project(lat, lon, zoom=2):
    """Web-Mercator pixel position of a point in the whole world map."""
    world = 256 * (2 ** zoom)
    x = (lon + 180) / 360 * world
    s = math.sin(math.radians(lat))
    y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * world
    return x, y


def _shown_coordinates(context):
    """Reads 'Lat: x, Lng: y' from the pin confirmation box."""
    el = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located((By.XPATH, "//p[contains(., 'Lat:')]")))
    m = re.search(r"Lat:\s*(-?\d+\.\d+),\s*Lng:\s*(-?\d+\.\d+)", el.text)
    assert m, f"Could not read coordinates from: {el.text!r}"
    return float(m.group(1)), float(m.group(2))


def _close(a, b):
    return abs(a - b) <= TOLERANCE


# ---------- Given ----------

@given('the geocoding service resolves the address "{address}" to latitude {lat:f}, longitude {lon:f} and the address "{resolved}"')
def step_service_knows_address(context, address, lat, lon, resolved):
    _mock(context)
    context.browser.execute_script(
        "window.__geoMock.addresses[arguments[0]] = "
        "{lat: arguments[1], lon: arguments[2], resolved: arguments[3]};",
        address, lat, lon, resolved)


@given('the geocoding service has no result for the address "{address}"')
def step_service_no_result(context, address):
    _mock(context)
    context.browser.execute_script(
        "delete window.__geoMock.addresses[arguments[0]];", address)


@given('browser geolocation access is denied')
def step_permission_denied(context):
    # The app never asks for browser geolocation (pin + search are always
    # available), so there is nothing to switch off here.
    _mock(context)


@given('the geocoding service is unreachable')
def step_service_unreachable(context):
    _mock(context)
    context.browser.execute_script("window.__geoMock.up = false;")
    context.geo_unreachable = True


# ---------- When ----------

@when('the Reporter opens the location picker')
def step_open_picker(context):
    _mock(context)
    context.browser.maximize_window()   # keeps the pixel offsets inside the map
    ActionChains(context.browser).scroll_to_element(_map(context)).perform()


@when('the Reporter searches for the address "{address}"')
def step_search_address(context, address):
    b = context.browser
    box = b.find_element(By.XPATH, "//input[@placeholder='Search for an address…']")
    box.clear()
    box.send_keys(address)
    b.find_element(By.XPATH, "//button[normalize-space()='Search']").click()


@when('the Reporter drops the pin at latitude {lat:f} and longitude {lon:f}')
def step_drop_pin(context, lat, lon):
    if abs(lat) > 90 or abs(lon) > 180:
        raise NotImplementedError(
            "The map cannot produce invalid coordinates; this is covered by the backend tests.")
    if _present(context, "//button[normalize-space()='Confirm location']"):
        raise NotImplementedError(
            "A pin already exists, so the map has zoomed in; the pixel maths assumes the start view.")
    x, y = _project(lat, lon)
    x0, y0 = _project(20, 0)               # LocationPicker starts at center [20, 0], zoom 2
    context.browser.execute_script(CLICK_JS, round(x - x0), round(y - y0))


@when('the Reporter confirms the location')
def step_confirm_location(context):
    b = context.browser
    if _wait_present(context, "//button[normalize-space()='Confirm location']"):
        context.picked = _shown_coordinates(context)
        b.find_element(By.XPATH, "//button[normalize-space()='Confirm location']").click()
        WebDriverWait(b, 10).until(EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(., 'Location confirmed')]")))
        context.location_picked = True
    else:
        # No pin exists, so there is nothing to confirm. The Reporter tries to
        # submit the report instead (required fields get placeholders so that
        # the browser's own validation does not stop the submit).
        context.picked = None
        for name, text in (("title", "Placeholder title"), ("description", "Placeholder description")):
            field = b.find_element(By.NAME, name)
            if not field.get_attribute("value"):
                field.send_keys(text)
        b.find_element(By.XPATH, "//button[@type='submit']").click()


@when('the Reporter cancels the location selection')
def step_cancel_selection(context):
    raise NotImplementedError("The location picker has no Cancel button.")


@when('the Reporter cancels the report form while choosing the location')
def step_cancel_report_form(context):
    raise NotImplementedError("The report form has no Cancel button.")


# ---------- Then ----------

@then('the location picker shows an address search bar and an interactive map')
def step_picker_shown(context):
    assert _map(context).is_displayed()
    assert context.browser.find_element(
        By.XPATH, "//input[@placeholder='Search for an address…']").is_displayed()


@then('the system displays the pin at latitude {lat:f} and longitude {lon:f} with the address "{resolved}"')
def step_pin_displayed(context, lat, lon, resolved):
    shown_lat, shown_lon = _shown_coordinates(context)
    assert _close(shown_lat, lat) and _close(shown_lon, lon), \
        f"Pin at ({shown_lat}, {shown_lon}), expected about ({lat}, {lon})"
    WebDriverWait(context.browser, 10).until(EC.visibility_of_element_located(
        (By.XPATH, f"//*[contains(., '{resolved}')]")))


@then('the coordinates latitude {lat:f} and longitude {lon:f} are saved for the report')
def step_coordinates_saved(context, lat, lon):
    assert context.picked is not None, "No location was confirmed"
    assert _close(context.picked[0], lat) and _close(context.picked[1], lon), \
        f"Confirmed {context.picked}, expected about ({lat}, {lon})"


@then('no coordinates are saved')
def step_no_coordinates(context):
    assert not _present(context, "//*[contains(., 'Location confirmed')]"), \
        "A location was confirmed although none should be saved"


@then('control returns to the report submission of UC1')
def step_returns_to_uc1(context):
    assert context.browser.find_element(
        By.XPATH, "//h2[normalize-space()='Submit an Aid Need']").is_displayed()
    assert context.browser.find_element(
        By.XPATH, "//button[@type='submit']").is_displayed()


@then('the system informs the Reporter that the address could not be resolved and prompts them to adjust the pin manually')
def step_address_not_resolved(context):
    WebDriverWait(context.browser, 10).until(EC.visibility_of_element_located(
        (By.XPATH, "//*[contains(., 'Address not found')]")))


@then('the system falls back to manual pin placement and address input')
def step_fallback(context):
    if getattr(context, "geo_unreachable", False):
        WebDriverWait(context.browser, 10).until(EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(., 'Search failed')]")))
    # Manual pin placement (map) and address input (search bar) stay available.
    assert _map(context).is_displayed()
    assert context.browser.find_element(
        By.XPATH, "//input[@placeholder='Search for an address…']").is_displayed()


@then('the position is rejected as invalid coordinates')
def step_position_rejected(context):
    raise NotImplementedError("Invalid coordinates cannot be produced through the map UI.")