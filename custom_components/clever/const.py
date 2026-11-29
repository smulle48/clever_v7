"""Constants for the Clever integration."""

from typing import Final

DOMAIN: Final = "clever"
PLATFORMS: Final = ["switch"]

CONF_EMAIL: Final = "email"
CONF_PASSWORD: Final = "password"

FIREBASE_API_KEY: Final = "AIzaSyCclOhPIonDgWAZoWfn3zInCB-G6h4aD-0"
BACKEND_API_KEY: Final = "Basic bW9iaWxlYXBwOmFwaWtleQ=="

FIREBASE_REQUEST_HEADERS: Final = {
    "accept": "*/*",
    "content-type": "application/json",
    "x-client-version": "iOS/FirebaseSDK/13.1.1/FirebaseCore-iOS",
    "x-ios-bundle-identifier": "com.clever.cleverapp",
    "accept-language": "da",
    "user-agent": (
        "FirebaseAuth.iOS/13.1.1 com.clever.cleverapp/26.44.1 "
        "iPhone/27.2.1 hw/iPhone14_7"
    ),
    "x-firebase-gmpid": "1:59507274536:ios:b44d817d7acda1f8b4161d",
}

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
