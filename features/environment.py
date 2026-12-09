from selenium import webdriver

def before_all(context):
    context.base_url = "http://localhost:3000"
    context.username = "reporter"       # seeded test user
    context.password = "Test1234!"      # seeded test password
    context.use_browser = context.config.userdata.get("browser") == "chrome"
    context.browser = None
    if context.use_browser:
        context.browser = webdriver.Chrome()
        context.browser.implicitly_wait(5)

def before_scenario(context, scenario):
    if "skip" in scenario.effective_tags:
        scenario.skip("Skipped: the report form has no Cancel button yet")
    if "selenium" in scenario.effective_tags and not context.use_browser:
        scenario.skip("Needs a real browser: run with -D browser=chrome")

def after_all(context):
    if context.browser:
        context.browser.quit()