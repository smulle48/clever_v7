"""URLs used by the Clever integration and the observed mobile-app flow."""

from typing import Final

FIREBASE_SIGN_IN_URL: Final = (
    "https://www.googleapis.com/identitytoolkit/v3/relyingparty/verifyPassword"
    "?key={api_key}"
)
FIREBASE_ACCOUNT_INFO_URL: Final = (
    "https://www.googleapis.com/identitytoolkit/v3/relyingparty/getAccountInfo"
    "?key={api_key}"
)
FIREBASE_REFRESH_URL: Final = (
    "https://securetoken.googleapis.com/v1/token?key={api_key}"
)

BACKEND_API_BASE_URL: Final = "https://mobileapp-backend.clever.dk/api/v6"
CHARGING_PROFILES_URL: Final = f"{BACKEND_API_BASE_URL}/chargingprofiles"
SMART_CHARGING_BOOST_URL: Final = (
    f"{BACKEND_API_BASE_URL}/smartcharging/chargepoints/"
    "{charge_point_id}/connectors/{connector_id}/boost"
)
SMART_CHARGING_TIMEBOX_BOOST_URL: Final = (
    f"{BACKEND_API_BASE_URL}/smartcharging/chargepoints/"
    "{charge_point_id}/connectors/{connector_id}/timebox-boost"
    "?durationInMinutes={duration_in_minutes}"
)
SMART_CHARGING_UNBOOST_URL: Final = (
    f"{BACKEND_API_BASE_URL}/smartcharging/chargepoints/"
    "{charge_point_id}/connectors/{connector_id}/unboost"
)

REPOSITORY_URL: Final = "https://github.com/smulle48/clever_v7"
