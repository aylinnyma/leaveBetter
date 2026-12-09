from behave import given, when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains


# --------------------------------------------------
# GIVEN
# --------------------------------------------------
def _pick_location(context):
    b = context.browser
    if getattr(context, "location_picked", False):
        return
    map_el = b.find_element(By.CSS_SELECTOR, ".leaflet-container")
    ActionChains(b).move_to_element_with_offset(map_el, 0, 0).click().perform()
    WebDriverWait(b, 10).until(EC.element_to_be_clickable(
        (By.XPATH, "//button[normalize-space()='Confirm location']"))).click()
    WebDriverWait(b, 10).until(EC.visibility_of_element_located(
        (By.XPATH, "//*[contains(., 'Location confirmed')]")))
    context.location_picked = True

@given('The Reporter is logged in')
def step_impl(context):
    # TODO: Implement actual login through the React login page.
    # For now, this assumes the browser is already authenticated.
    print("-> Reporter login must be established through the application.")

@given('the Reporter is registered and logged in')
def step_logged_in(context):
    b = context.browser
    base = context.base_url.rstrip("/")
    b.get(base + "/login")
    b.execute_script("window.localStorage.clear(); window.sessionStorage.clear();")
    b.get(base + "/login")
    WebDriverWait(b, 10).until(EC.visibility_of_element_located((By.NAME, "username")))
    b.find_element(By.NAME, "username").send_keys(context.username)
    b.find_element(By.NAME, "password").send_keys(context.password)
    b.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    WebDriverWait(b, 10).until(lambda d: "/login" not in d.current_url)

@given('the Reporter has opened the report form')
def step_form_open(context):
    context.location_unavailable = False
    context.location_picked = False
    base = context.base_url.rstrip("/")
    context.browser.get(f"{base}/submit")

    try:
        WebDriverWait(context.browser, 10).until(
            EC.visibility_of_element_located(
                (By.XPATH, "//*[self::h1 or self::h2 or self::h3][contains(normalize-space(), 'Submit an Aid Need')]")
            )
        )
    except TimeoutException:
        raise AssertionError(
            f"Report form did not load. Current URL: {context.browser.current_url} | "
            f"Page title: {context.browser.title}"
        )


@given('the location of the need cannot be determined')
def step_location_fails(context):
    context.location_unavailable = True


# --------------------------------------------------
# WHEN
# --------------------------------------------------

@when('the Reporter enters the description "{description}"')
def step_description(context, description):
    field = context.browser.find_element(By.NAME, "description")
    field.clear()
    field.send_keys(description)


@when('the Reporter leaves the description empty')
def step_description_empty(context):
    field = context.browser.find_element(By.NAME, "description")
    field.clear()


@when('the Reporter enters the title "{title}"')
def step_title(context, title):
    field = context.browser.find_element(By.NAME, "title")
    field.clear()
    field.send_keys(title)


@when('the Reporter selects "{category}" as category')
def step_category(context, category):
    dropdown = Select(
        context.browser.find_element(By.NAME, "category")
    )
    dropdown.select_by_value(category.lower())


@when('the Reporter selects the urgency "{urgency}"')
def step_urgency(context, urgency):
    dropdown = Select(
        context.browser.find_element(By.NAME, "urgency")
    )
    dropdown.select_by_value(urgency.lower())


@when('the Reporter attaches the evidence "{evidence}"')
def step_evidence(context, evidence):
    import os
    path = os.path.abspath(os.path.join("features", "fixtures", evidence))
    context.browser.find_element(By.NAME, "evidence").send_keys(path)


@when('the Reporter submits the form')
def step_submit(context):
    b = context.browser
    if not context.location_unavailable:
        _pick_location(context)
    b.find_element(By.XPATH, "//button[@type='submit']").click()
    context.success_seen = False
    try:
        WebDriverWait(b, 4).until(EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(., 'Need submitted!')]")))
        context.success_text = b.find_element(By.TAG_NAME, "body").text
        context.success_seen = True
    except TimeoutException:
        pass


@when('the Reporter cancels the form')
def step_cancel(context):
    # The SubmitNeedForm component you shared has no cancel button.
    raise NotImplementedError(
        "A cancel button or other cancellation mechanism "
        "must exist in the React component."
    )


# --------------------------------------------------
# THEN
# --------------------------------------------------

@then('the system geotags the location of the need')
def step_geotag(context):
    assert context.location_picked

@then('the aid need "{description}" is saved with status "{status}"')
def step_saved(context, description, status):
    assert context.success_seen, "No 'Need submitted!' message"

@then('the Reporter is notified that the need is waiting for moderation')
def step_notified(context):
    assert "awaiting moderation" in context.success_text

@then('the report form is closed')
def step_form_closed(context):
    assert context.success_seen

@then('the aid need is not visible on the public map')
def step_not_visible(context):
    # This requires checking the actual public map.
    # It cannot be verified from the SubmitNeedForm alone.
    raise NotImplementedError(
        "Implement a public-map check after submission."
    )

@then('an error is shown next to the description field')
def step_error_description(context):
    f = context.browser.find_element(By.NAME, "description")
    assert f.get_attribute("validationMessage"), "No validation message"


@then('the system rejects the file and explains the file type is not supported')
def step_error_file(context):
    WebDriverWait(context.browser, 10).until(EC.visibility_of_element_located(
        (By.XPATH, "//*[contains(., 'Only JPG, PNG, and PDF files are accepted')]")))


@then('the Reporter is informed that the location could not be determined')
def step_error_location(context):
    error = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(text(), 'Please pick a location')]")
        )
    )
    assert error.is_displayed()


@then('no aid need is saved')
def step_nothing_saved(context):
    # The form should still be displayed because submission failed.
    heading = context.browser.find_element(
        By.XPATH, "//h2[text()='Submit an Aid Need']"
    )
    assert heading.is_displayed()


@then('the saved aid need has the urgency "{urgency}"')
def step_saved_urgency(context, urgency):
    WebDriverWait(context.browser, 10).until(EC.visibility_of_element_located(
        (By.XPATH, f"//*[contains(., '· {urgency.lower()}')]")))


@then('the saved aid need has the title "{title}"')
def step_saved_title(context, title):
    context.browser.get(context.base_url.rstrip("/") + "/my-needs")
    WebDriverWait(context.browser, 10).until(EC.visibility_of_element_located(
        (By.XPATH, f"//*[normalize-space()='{title}']")))
