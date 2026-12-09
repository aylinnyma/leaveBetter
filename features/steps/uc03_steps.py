from behave import given, when, then


# ---------- helpers (the tiny fake "app") ----------

def _geo(context):
    if not hasattr(context, "geo"):
        context.geo = {
            "opened": False, "map_shown": False,
            "permission_denied": False, "service_up": True,
            "addresses": {},        # address -> (lat, lon, resolved address)
            "positions": {},        # (lat, lon) -> resolved address
            "pin": None,            # (lat, lon, resolved address or None)
            "message": None, "fallback": None, "invalid": False,
            "coords": None,         # coordinates saved for the report
            "returned_to_uc1": False,
        }
    return context.geo


def _valid(lat, lon):
    return -90 <= lat <= 90 and -180 <= lon <= 180


# ---------- Given ----------
# (the Background steps come from uc01_steps.py)

@given('the geocoding service resolves the address "{address}" to latitude {lat:f}, longitude {lon:f} and the address "{resolved}"')
def step_service_knows_address(context, address, lat, lon, resolved):
    g = _geo(context)
    g["addresses"][address] = (lat, lon, resolved)
    g["positions"][(lat, lon)] = resolved


@given('the geocoding service has no result for the address "{address}"')
def step_service_no_result(context, address):
    _geo(context)["addresses"].pop(address, None)


@given('browser geolocation access is denied')
def step_permission_denied(context):
    _geo(context)["permission_denied"] = True


@given('the geocoding service is unreachable')
def step_service_unreachable(context):
    _geo(context)["service_up"] = False


# ---------- When ----------

@when('the Reporter opens the location picker')
def step_open_picker(context):
    g = _geo(context)
    g["opened"] = True
    g["map_shown"] = True
    if g["permission_denied"]:
        g["fallback"] = "manual"


@when('the Reporter searches for the address "{address}"')
def step_search_address(context, address):
    g = _geo(context)
    assert g["opened"], "The location picker is not open"
    g["pin"] = None
    g["message"] = None
    if not g["service_up"]:                       # A2: service unreachable
        g["fallback"] = "manual"
        return
    if address in g["addresses"]:
        g["pin"] = g["addresses"][address]
    else:                                         # A1: address not found
        g["message"] = "Address could not be resolved. Adjust the pin manually."


@when('the Reporter drops the pin at latitude {lat:f} and longitude {lon:f}')
def step_drop_pin(context, lat, lon):
    g = _geo(context)
    assert g["opened"], "The location picker is not open"
    g["message"] = None
    g["invalid"] = False
    if not _valid(lat, lon):
        g["invalid"] = True
        g["pin"] = None
        return
    # Without the service, the pin position itself gives the coordinates
    g["pin"] = (lat, lon, g["positions"].get((lat, lon)) if g["service_up"] else None)


@when('the Reporter confirms the location')
def step_confirm_location(context):
    g = _geo(context)
    if g["pin"] is None:                          # no valid coordinates (A2, step 3)
        g["coords"] = None
        context.errors.add("location")            # same flag UC1 uses in its A3
        context.location_ok = False
        return
    g["coords"] = (g["pin"][0], g["pin"][1])
    g["returned_to_uc1"] = True                   # step 7: back to UC1


@when('the Reporter cancels the location selection')
def step_cancel_selection(context):
    g = _geo(context)
    g["coords"] = None
    g["pin"] = None


@when('the Reporter cancels the report form while choosing the location')
def step_cancel_report_form(context):
    g = _geo(context)
    g["coords"] = None
    g["pin"] = None
    context.form = None


# ---------- Then ----------

@then('the location picker shows an address search bar and an interactive map')
def step_picker_shown(context):
    assert _geo(context)["map_shown"]


@then('the system displays the pin at latitude {lat:f} and longitude {lon:f} with the address "{resolved}"')
def step_pin_displayed(context, lat, lon, resolved):
    assert _geo(context)["pin"] == (lat, lon, resolved)


@then('the coordinates latitude {lat:f} and longitude {lon:f} are saved for the report')
def step_coordinates_saved(context, lat, lon):
    assert _geo(context)["coords"] == (lat, lon)


@then('no coordinates are saved')
def step_no_coordinates(context):
    assert _geo(context)["coords"] is None


@then('control returns to the report submission of UC1')
def step_returns_to_uc1(context):
    assert _geo(context)["returned_to_uc1"]


@then('the system informs the Reporter that the address could not be resolved and prompts them to adjust the pin manually')
def step_address_not_resolved(context):
    message = _geo(context)["message"]
    assert message and message.startswith("Address could not be resolved")


@then('the system falls back to manual pin placement and address input')
def step_fallback(context):
    assert _geo(context)["fallback"] == "manual"


@then('the position is rejected as invalid coordinates')
def step_position_rejected(context):
    g = _geo(context)
    assert g["invalid"] and g["pin"] is None