from behave import given, when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


# --------------------------------------------------
# GIVEN
# --------------------------------------------------

@given('The Reporter is logged in')
def step_impl(context):
    # TODO: Implement actual login through the React login page.
    # For now, this assumes the browser is already authenticated.
    print("-> Reporter login must be established through the application.")

@given('the Reporter is registered and logged in')
def step_logged_in(context):
    base = context.base_url.rstrip("/")
    context.browser.get(f"{base}/login")
    try:
        email_input = WebDriverWait(context.browser, 5).until(
            EC.visibility_of_element_located((By.NAME, "email"))
        )
        email_input.send_keys("reporter@example.com")
    except TimeoutException:
        inputs = [
            (el.get_attribute("name"), el.get_attribute("type"), el.get_attribute("placeholder"))
            for el in context.browser.find_elements(By.TAG_NAME, "input")
        ]
        raise AssertionError(
            f"URL: {context.browser.current_url} | Title: {context.browser.title} | Inputs: {inputs}"
        )

@given('the Reporter has opened the report form')
def step_form_open(context):
    context.location_unavailable = False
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
    # Leave the LocationPicker without a selected location.
    # The form should display its validation error when submitted.
    pass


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

    file_path = os.path.abspath(evidence)

    file_input = context.browser.find_element(
        By.NAME, "evidence"
    )

    file_input.send_keys(file_path)


@when('the Reporter submits the form')
def step_submit(context):
    button = context.browser.find_element(
        By.XPATH, "//button[@type='submit' and contains(., 'Submit Need')]"
    )
    button.click()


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
    confirmation = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(text(), 'Location confirmed')]")
        )
    )
    assert confirmation.is_displayed()


@then('the aid need "{description}" is saved with status "{status}"')
def step_saved(context, description, status):
    if status.lower() == "pending review":
        success = WebDriverWait(context.browser, 10).until(
            EC.visibility_of_element_located(
                (By.XPATH, "//*[contains(text(), 'Need submitted!')]")
            )
        )
        assert success.is_displayed()
    else:
        raise NotImplementedError(
            "The SubmitNeedForm success message does not expose "
            "the saved aid need's status."
        )


@then('the aid need is not visible on the public map')
def step_not_visible(context):
    # This requires checking the actual public map.
    # It cannot be verified from the SubmitNeedForm alone.
    raise NotImplementedError(
        "Implement a public-map check after submission."
    )


@then('the Reporter is notified that the need is waiting for moderation')
def step_notified(context):
    message = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(text(), 'awaiting moderation')]")
        )
    )
    assert message.is_displayed()


@then('an error is shown next to the description field')
def step_error_description(context):
    description_label = context.browser.find_element(
        By.XPATH,
        "//label[contains(., 'Description')]"
    )

    error = description_label.find_elements(
        By.XPATH, ".//span"
    )

    assert error, "No description error was displayed."


@then('the system rejects the file and explains the file type is not supported')
def step_error_file(context):
    error = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(text(), 'file') or contains(text(), 'File')]")
        )
    )
    assert error.is_displayed()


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


@then('the report form is closed')
def step_form_closed(context):
    success = WebDriverWait(context.browser, 10).until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(text(), 'Need submitted!')]")
        )
    )
    assert success.is_displayed()


@then('the saved aid need has the urgency "{urgency}"')
def step_saved_urgency(context, urgency):
    # The current success message does not display saved urgency.
    raise NotImplementedError(
        "Verify urgency through the resulting need details or API."
    )


@then('the saved aid need has the title "{title}"')
def step_saved_title(context, title):
    # The current success message does not display the saved title.
    raise NotImplementedError(
        "Verify title through the resulting need details or API."
    )
