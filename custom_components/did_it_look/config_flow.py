"""Set it up from Settings, Devices & services. The options are the same as in configuration.yaml."""
from urllib.parse import urlsplit

import probatio

from homeassistant.config_entries import ConfigFlow, OptionsFlowWithReload
from homeassistant.core import callback

from . import DEFAULTS, DOMAIN, other_sentry


def _form(options):
    return probatio.Schema({
        probatio.Required("read_again", default=options["read_again"]): bool,
        probatio.Required("ask_the_trace", default=options["ask_the_trace"]): bool,
        probatio.Optional("sentry_dsn", description={"suggested_value": options["sentry_dsn"]}): str,
        probatio.Required("send_text", default=options["send_text"]): bool,
    })


def is_dsn(text):
    """The address of a Sentry project: https://key@host/number. The library that knows it may not be installed yet."""
    try:
        url = urlsplit(text)
        url.port  # fails if it is not a number
    except ValueError:
        return False
    return bool(url.scheme in ("http", "https") and url.username and url.hostname
                and url.path.rpartition("/")[2].isdecimal())


def _errors(hass, answers):
    if not (dsn := answers.get("sentry_dsn")):
        return {}
    if other_sentry(hass):
        return {"sentry_dsn": "other_sentry"}
    return {} if is_dsn(dsn) else {"sentry_dsn": "bad_dsn"}


class DidItLookFlow(ConfigFlow, domain=DOMAIN):
    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return DidItLookOptions()

    async def async_step_user(self, user_input=None):
        if DOMAIN in self.hass.data:
            return self.async_abort(reason="yaml")
        errors = _errors(self.hass, user_input or {})
        if user_input is not None and not errors:
            return self.async_create_entry(title="Did it look?", data={}, options=user_input)
        return self.async_show_form(step_id="user", data_schema=_form(DEFAULTS | (user_input or {})), errors=errors)


class DidItLookOptions(OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        errors = _errors(self.hass, user_input or {})
        if user_input is not None and not errors:
            return self.async_create_entry(data=user_input)
        return self.async_show_form(
            step_id="init", data_schema=_form(DEFAULTS | (user_input or self.config_entry.options)), errors=errors)
