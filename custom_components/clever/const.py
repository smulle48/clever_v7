"""Constants for the Clever integration."""

from typing import Final

DOMAIN: Final = "clever"
PLATFORMS: Final = ["switch"]

CONF_EMAIL: Final = "email"
CONF_PASSWORD: Final = "password"

FIREBASE_API_KEY: Final = "AIzaSyCclOhPIonDgWAZoWfn3zInCB-G6h4aD-0"
BACKEND_API_KEY: Final = "Basic bW9iaWxlYXBwOmFwaWtleQ=="
BACKEND_API_BASE: Final = "https://mobileapp-backend.clever.dk/api/v6"
FIREBASE_SIGN_IN_URL: Final = (
    "https://www.googleapis.com/identitytoolkit/v3/relyingparty/verifyPassword"
)
FIREBASE_REFRESH_URL: Final = "https://securetoken.googleapis.com/v1/token"

REQUEST_HEADERS: Final = {
    "accept": "*/*",
    "content-type": "application/json",
    "app-version": "26.44.1",
    "app-os": "27.2.1",
    "app-platform": "iOS",
    "app-device": "iPhone14,7",
    "accept-language": "da",
    "user-agent": "Clever/808 CFNetwork/3896.200.61 Darwin/27.2.0",
}
