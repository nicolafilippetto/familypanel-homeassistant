"""Small client for the Family Panel shopping list."""

from __future__ import annotations

from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout

from .const import BASE_URL, SYNC_PATH

# The hosting refuses clients that mention "Python", as Home Assistant does by default.
USER_AGENT = "FamilyPanel-HomeAssistant"


class FamilyPanelError(Exception):
    """Family Panel cannot be reached or gave an unusable answer."""


class FamilyPanelAuthError(FamilyPanelError):
    """The personal code is not valid (anymore)."""


class FamilyPanelClient:
    """Talk to Family Panel with a personal code."""

    def __init__(self, session: ClientSession, token: str) -> None:
        """Initialize the client."""
        self._session = session
        self._token = token

    async def async_check(self) -> str:
        """Check the code and return the name of the family. Changes nothing."""
        return str((await self._async_request("GET")).get("famiglia", ""))

    async def async_sync(
        self, list_id: str, items: list[dict[str, str]]
    ) -> dict[str, list[str]]:
        """Send the whole list and return what is left to do on this side."""
        data = await self._async_request("POST", {"lista": list_id, "articoli": items})
        result: dict[str, list[str]] = {}
        for key in ("aggiungi", "completa", "togli"):
            values = data.get(key)
            if not isinstance(values, list):
                raise FamilyPanelError("Unexpected answer")
            result[key] = [str(value) for value in values]
        return result

    async def _async_request(
        self, method: str, payload: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        try:
            async with self._session.request(
                method,
                BASE_URL + SYNC_PATH,
                json=payload,
                headers={
                    "Authorization": f"Bearer {self._token}",
                    "User-Agent": USER_AGENT,
                },
                timeout=ClientTimeout(total=20),
                allow_redirects=False,
            ) as response:
                if response.status == 401:
                    raise FamilyPanelAuthError("The code is not valid")
                if response.status != 200:
                    raise FamilyPanelError(f"HTTP status {response.status}")
                data = await response.json()
        except (ClientError, TimeoutError, ValueError) as err:
            raise FamilyPanelError(str(err) or type(err).__name__) from err
        if not isinstance(data, dict) or data.get("ok") is not True:
            raise FamilyPanelError("Unexpected answer")
        return data
