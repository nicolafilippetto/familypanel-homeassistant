"""Config flow for Family Panel."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_TOKEN
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import FamilyPanelAuthError, FamilyPanelClient, FamilyPanelError
from .const import BASE_URL, CONF_LIST, DOMAIN

_LOGGER = logging.getLogger(__name__)

TOKEN_FIELD = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))
LIST_FIELD = EntitySelector(
    EntitySelectorConfig(
        filter=[
            {
                "domain": "todo",
                "supported_features": ["todo.TodoListEntityFeature.CREATE_TODO_ITEM"],
            }
        ]
    )
)
PLACEHOLDERS = {"profile_url": f"{BASE_URL}/app/profilo#voce"}


class FamilyPanelConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ask for the personal code and the list."""

    VERSION = 1

    async def _async_check(self, token: str) -> tuple[str, dict[str, str]]:
        """Return the name of the family, or the error to show."""
        client = FamilyPanelClient(async_get_clientsession(self.hass), token)
        try:
            return await client.async_check(), {}
        except FamilyPanelAuthError:
            return "", {CONF_TOKEN: "invalid_auth"}
        except FamilyPanelError as err:
            _LOGGER.debug("Family Panel check failed: %s", err)
            return "", {"base": "cannot_connect"}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the first step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            token = user_input[CONF_TOKEN].strip()
            await self.async_set_unique_id(user_input[CONF_LIST])
            self._abort_if_unique_id_configured()
            family, errors = await self._async_check(token)
            if not errors:
                return self.async_create_entry(
                    title=family or "Family Panel",
                    data={CONF_TOKEN: token, CONF_LIST: user_input[CONF_LIST]},
                )
        schema = vol.Schema(
            {
                vol.Required(CONF_TOKEN): TOKEN_FIELD,
                vol.Required(CONF_LIST): LIST_FIELD,
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
            description_placeholders=PLACEHOLDERS,
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """The code was changed on Family Panel."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the new code."""
        errors: dict[str, str] = {}
        if user_input is not None:
            token = user_input[CONF_TOKEN].strip()
            _, errors = await self._async_check(token)
            if not errors:
                return self.async_update_reload_and_abort(
                    self._get_reauth_entry(), data_updates={CONF_TOKEN: token}
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_TOKEN): TOKEN_FIELD}),
            errors=errors,
            description_placeholders=PLACEHOLDERS,
        )
