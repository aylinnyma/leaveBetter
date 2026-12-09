from behave import given, when, then

ALLOWED_TYPES = (".jpg", ".png", ".pdf")

@given('The Reporter is logged in')
def step_impl(context):

    print("-> Reporter is logged in successfully.")

@given('the Reporter is registered and logged in')
def step_logged_in(context):
    context.logged_in = True
    context.saved = []          # needs saved so far
    context.location_ok = True


@given('the Reporter has opened the report form')
def step_form_open(context):
    context.form = {"title": "", "description": "", "category": None, "urgency": "Medium", "evidence": None}
    context.errors = set()
    context.notified = False


@given('the location of the need cannot be determined')
def step_location_fails(context):
    context.location_ok = False


@when('the Reporter enters the description "{description}"')
def step_description(context, description):
    context.form["description"] = description


@when('the Reporter leaves the description empty')
def step_description_empty(context):
    context.form["description"] = ""


@when('the Reporter selects "{category}" as category')
def step_category(context, category):
    context.form["category"] = category


@when('the Reporter attaches the evidence "{evidence}"')
def step_evidence(context, evidence):
    context.errors.discard("evidence")
    if evidence.lower().endswith(ALLOWED_TYPES):
        context.form["evidence"] = evidence
    else:
        context.errors.add("evidence")


@when('the Reporter submits the form')
def step_submit(context):
    context.errors.difference_update({"title", "description", "category", "location"})
    if not context.form["title"]:
        context.errors.add("title")
    if not context.form["description"]:
        context.errors.add("description")
    if not context.form["category"]:
        context.errors.add("category")
    if context.errors & {"title", "description", "category"}:
        return
    if not context.location_ok:
        context.errors.add("location")
        return
    context.need = {
        "title": context.form["title"],
        "description": context.form["description"],
        "category": context.form["category"],
        "evidence": context.form["evidence"],
        "location": "geotagged",
        "status": "Pending Review",
        "urgency": context.form["urgency"],
    }
    context.saved.append(context.need)
    context.notified = True
    context.form = None          # form closes after a successful submit


@when('the Reporter cancels the form')
def step_cancel(context):
    context.form = None


@then('the system geotags the location of the need')
def step_geotag(context):
    assert context.need["location"] is not None


@then('the aid need "{description}" is saved with status "{status}"')
def step_saved(context, description, status):
    matches = [n for n in context.saved if n["description"] == description]
    assert matches, f"No need saved with description '{description}'"
    assert matches[-1]["status"] == status


@then('the aid need is not visible on the public map')
def step_not_visible(context):
    assert context.need["status"] != "Verified"


@then('the Reporter is notified that the need is waiting for moderation')
def step_notified(context):
    assert context.notified


@then('an error is shown next to the description field')
def step_error_description(context):
    assert "description" in context.errors


@then('the system rejects the file and explains the file type is not supported')
def step_error_file(context):
    assert "evidence" in context.errors


@then('the Reporter is informed that the location could not be determined')
def step_error_location(context):
    assert "location" in context.errors


@then('no aid need is saved')
def step_nothing_saved(context):
    assert len(context.saved) == 0


@then('the report form is closed')
def step_form_closed(context):
    assert context.form is None

@when('the Reporter selects the urgency "{urgency}"')
def step_urgency(context, urgency):
    context.form["urgency"] = urgency


@then('the saved aid need has the urgency "{urgency}"')
def step_saved_urgency(context, urgency):
    assert context.need["urgency"] == urgency

@when('the Reporter enters the title "{title}"')
def step_title(context, title):
    context.form["title"] = title


@then('the saved aid need has the title "{title}"')
def step_saved_title(context, title):
    assert context.need["title"] == title