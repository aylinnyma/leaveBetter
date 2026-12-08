from behave import given, when, then
import re

VOLUNTEER = "Volunteer 1"
OPEN_STATUSES = ("Verified", "In Progress")      # needs that accept offers


# ---------- helpers (the tiny fake "app") ----------

def _need(context, description):
    """Needs are created by the UC5 step; add the fields UC9 needs."""
    need = context.needs[description]
    need.setdefault("reporter", "Reporter 1")
    need.setdefault("under_review", False)
    return need


def _new_form():
    return {"contributions": [], "message": "", "availability": "", "contact": ""}

def _valid_contact(contact):
    email = re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", contact)
    phone = re.fullmatch(r"\+?\d{7,15}", contact.replace(" ", ""))
    return bool(email or phone)

def _open_form(context, description):
    need = _need(context, description)
    context.current = description
    context.errors.discard("own_need")
    if need["reporter"] == context.volunteer:        # self-commitment rule
        context.errors.add("own_need")
        return
    if need["under_review"]:                         # A2: warning first
        context.warning_shown = True
        return
    context.form = _new_form()


def _public_view(commitment):
    """What anyone can see: no contact details."""
    return {k: v for k, v in commitment.items() if k not in ("contact", "visible_to")}


# ---------- Given ----------

@given('the Volunteer is registered and logged in')
def step_volunteer_logged_in(context):
    context.volunteer = VOLUNTEER
    context.needs = {}
    context.commitments = []
    context.notifications = []
    context.confirmation = None
    context.form = None
    context.current = None
    context.warning_shown = False
    context.can_return_to_map = False
    context.errors = set()


@given('the need "{description}" was submitted by another user')
def step_submitted_by_other(context, description):
    _need(context, description)["reporter"] = "Reporter 1"


@given('the need "{description}" was submitted by the Volunteer themselves')
def step_submitted_by_self(context, description):
    _need(context, description)["reporter"] = context.volunteer


@given('the need "{description}" carries the "Under review" marker')
def step_under_review(context, description):
    _need(context, description)["under_review"] = True


@given('the need "{description}" has been resolved in the meantime')
def step_resolved(context, description):
    _need(context, description)["status"] = "Resolved"


@given('another Volunteer has already offered help for the need "{description}"')
def step_other_volunteer(context, description):
    need = _need(context, description)
    context.commitments.append({
        "need": description, "volunteer": "Volunteer 2",
        "contributions": ["Materials"], "message": "", "contact": "other@example.com",
        "status": "Offered",
        "visible_to": [need["reporter"]],
    })
    need["status"] = "In Progress"


@given('the Volunteer has opened the offer form for the need "{description}"')
def step_given_form_open(context, description):
    _open_form(context, description)
    assert context.form is not None, "The offer form did not open"


# ---------- When ----------

@when('the Volunteer opens the offer form for the need "{description}"')
def step_open_form(context, description):
    _open_form(context, description)


@when('the Volunteer confirms to proceed despite the warning')
def step_confirm_warning(context):
    assert context.warning_shown
    context.form = _new_form()


@when('the Volunteer declines to proceed despite the warning')
def step_decline_warning(context):
    assert context.warning_shown
    context.form = None


@when('the Volunteer selects the contribution types "{contributions}"')
def step_contributions(context, contributions):
    assert context.form is not None, "The offer form is not open"
    context.form["contributions"] = [c.strip() for c in contributions.split(",")]


@when('the Volunteer enters the message "{message}"')
def step_message(context, message):
    assert context.form is not None, "The offer form is not open"
    context.form["message"] = message


@when('the Volunteer enters the contact details "{contact}"')
def step_contact(context, contact):
    assert context.form is not None, "The offer form is not open"
    context.form["contact"] = contact


@when('the Volunteer submits the offer')
def step_submit(context):
    assert context.form is not None, "The offer form is not open"
    context.errors.difference_update({"contribution_types", "availability", "contact", "need_unavailable"})
    form = context.form

    # step 5: validate the input (A1)
    if not form["contributions"]:
        context.errors.add("contribution_types")
    if not form["availability"]:
        context.errors.add("availability")
    if form["contact"] and not _valid_contact(form["contact"]):
        context.errors.add("contact")
    if {"contribution_types", "availability", "contact"} & context.errors:
        return

    # step 5: is the need still available? (A3)
    need = _need(context, context.current)
    if need["status"] not in OPEN_STATUSES:
        context.errors.add("need_unavailable")
        context.can_return_to_map = True
        return

    # step 6: save the commitment and update the need
    context.commitments.append({
        "need": context.current,
        "volunteer": context.volunteer,
        "contributions": form["contributions"],
        "message": form["message"],
        "contact": form["contact"],
        "status": "Offered",
        "visible_to": [need["reporter"]],
        "availability": form["availability"],
    })

    if need["status"] == "Verified":
        need["status"] = "In Progress"

    # steps 7-8: notify the Reporter, confirm to the Volunteer
    context.notifications.append({"to": need["reporter"], "text": "New aid offer"})
    context.confirmation = "Offer submitted"
    context.form = None


@when('the Volunteer cancels the offer form')
def step_cancel(context):
    context.form = None


# ---------- Then ----------

@then('the aid commitment for the need "{description}" is saved')
def step_commitment_saved(context, description):
    mine = [c for c in context.commitments
            if c["need"] == description and c["volunteer"] == context.volunteer]
    assert mine, f"No commitment saved for '{description}'"


@then('the need "{description}" has {count:d} aid commitments')
def step_commitment_count(context, description, count):
    actual = len([c for c in context.commitments if c["need"] == description])
    assert actual == count, f"Expected {count} commitments, found {actual}"


@then('the Reporter is notified about the new aid offer')
def step_reporter_notified(context):
    reporter = _need(context, context.current)["reporter"]
    assert any(n["to"] == reporter for n in context.notifications)


@then('the Reporter is not notified')
def step_reporter_not_notified(context):
    assert not context.notifications


@then('the Volunteer sees the confirmation "{text}"')
def step_confirmation(context, text):
    assert context.confirmation == text


@then('validation errors are shown next to the contribution type and availability fields')
def step_validation_errors(context):
    assert {"contribution_types", "availability"} <= context.errors


@then('no aid commitment is saved')
def step_no_commitment(context):
    mine = [c for c in context.commitments if c["volunteer"] == context.volunteer]
    assert not mine


@then('the system shows a warning that the need is under review')
def step_warning_shown(context):
    assert context.warning_shown
    assert context.form is None        # form stays closed until confirmed


@then('the offer form is displayed')
def step_form_displayed(context):
    assert context.form is not None


@then('the offer form is not opened')
def step_form_not_opened(context):
    assert context.form is None


@then('the offer form is closed')
def step_form_closed(context):
    assert context.form is None


@then('the system does not allow the offer')
def step_not_allowed(context):
    assert "own_need" in context.errors
    assert context.form is None


@then('the system informs the Volunteer that the need is no longer available')
def step_unavailable(context):
    assert "need_unavailable" in context.errors


@then('the Volunteer can return to the map to choose another need')
def step_return_to_map(context):
    assert context.can_return_to_map


@then('the contact details are visible only to the Reporter of the need')
def step_contact_visible_only_reporter(context):
    reporter = _need(context, context.current)["reporter"]
    commitment = context.commitments[-1]
    assert commitment["visible_to"] == [reporter]


@then('the contact details are not exposed publicly')
def step_contact_not_public(context):
    assert "contact" not in _public_view(context.commitments[-1])

@then('the aid commitment for the need "{description}" has the status "{status}"')
def step_commitment_status(context, description, status):
    mine = [c for c in context.commitments
            if c["need"] == description and c["volunteer"] == context.volunteer]
    assert mine, f"No commitment from this Volunteer for '{description}'"
    assert mine[-1]["status"] == status

@when('the Volunteer enters the availability "{availability}"')
def step_availability(context, availability):
    assert context.form is not None, "The offer form is not open"
    context.form["availability"] = availability

@then('a validation error is shown next to the contact details field')
def step_contact_error(context):
    assert "contact" in context.errors