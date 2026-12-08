from selenium import webdriver

'''
def before_all(context):
    # This will launch the Chrome browser before tests start
    context.browser = webdriver.Chrome()
    context.browser.implicitly_wait(5)

def after_all(context):
    # This will close the browser after tests finish
    context.browser.quit()

# features/environment.py
'''


def before_all(context):
    context.base_url = "http://localhost:3000"
    context.browser = None

    if context.config.userdata.get("browser") == "chrome":
        context.browser = webdriver.Chrome()
        context.browser.implicitly_wait(5)


def after_all(context):
    if context.browser:
        context.browser.quit()
