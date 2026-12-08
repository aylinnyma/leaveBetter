from behave import given, then
from selenium.webdriver.common.by import By

@given('the browser opens LeaveBetter')
def step_open_leavebetter(context):
    context.browser.get(context.base_url)


@then('the LeaveBetter page should be displayed')
def step_check_page(context):
    assert "localhost:3000" in context.browser.current_url

    body = context.browser.find_element(By.TAG_NAME, "body")

    assert body.text.strip() != "", "The page is empty!"