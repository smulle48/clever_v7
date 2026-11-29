# Clever integration URLs

The integration's URL constants are maintained in
`custom_components/clever/urls.py`. This file describes their purpose.
Credential and identifier values are placeholders; do not put account tokens
or personal identifiers here.

## Firebase

| Method | URL | Purpose |
| --- | --- | --- |
| `POST` | `https://www.googleapis.com/identitytoolkit/v3/relyingparty/verifyPassword?key={FIREBASE_API_KEY}` | Sign in with email and password. Used by the integration. |
| `POST` | `https://securetoken.googleapis.com/v1/token?key={FIREBASE_API_KEY}` | Refresh Firebase ID tokens. Used by the integration. |
| `POST` | `https://www.googleapis.com/identitytoolkit/v3/relyingparty/getAccountInfo?key={FIREBASE_API_KEY}` | Fetch Firebase account details. Observed in the mobile-app login flow; not used by the integration. |

`FIREBASE_API_KEY` is the fixed app key from the Firebase request URL. The
returned `idToken` is a bearer token, not an API key.

## Clever backend

Base URL: `https://mobileapp-backend.clever.dk/api/v6`

| Method | URL | Purpose |
| --- | --- | --- |
| `GET` | `https://mobileapp-backend.clever.dk/api/v6/chargingprofiles` | Discover charge points and connector IDs. |
| `POST` | `https://mobileapp-backend.clever.dk/api/v6/smartcharging/chargepoints/{chargePointId}/connectors/{connectorId}/boost` | Boost button. |
| `POST` | `https://mobileapp-backend.clever.dk/api/v6/smartcharging/chargepoints/{chargePointId}/connectors/{connectorId}/timebox-boost?durationInMinutes=60` | 60-minute timebox boost button. |
| `POST` | `https://mobileapp-backend.clever.dk/api/v6/smartcharging/chargepoints/{chargePointId}/connectors/{connectorId}/timebox-boost?durationInMinutes=180` | 180-minute timebox boost button. |
| `POST` | `https://mobileapp-backend.clever.dk/api/v6/smartcharging/chargepoints/{chargePointId}/connectors/{connectorId}/unboost` | Unboost button. |

The backend requests use a Firebase ID token in the `Authorization` header and
the app's fixed `x-api-key` header. Clever manages the single active charging
mode. Home Assistant buttons send actions without tracking or displaying the
active mode, which the profile response does not expose.

## Repository

`https://github.com/smulle48/clever_v7`
