"""Constants for the Family Panel integration."""

from datetime import timedelta

DOMAIN = "familypanel"

BASE_URL = "https://www.familypanel.it"
SYNC_PATH = "/api/spesa/sincronizza"

CONF_LIST = "list"

UPDATE_INTERVAL = timedelta(minutes=5)
