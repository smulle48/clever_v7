# Clever Home Assistant integration

This custom integration creates one **Intelligent charging** switch for each
charge-point connector returned by Clever's charging-profiles API.

## Installation

Copy `custom_components/clever` into the `custom_components` directory of your
Home Assistant configuration, restart Home Assistant, then add **Clever** from
**Settings > Devices & services**.

The config flow asks for the Clever account email and password, the Firebase
web API key, and the backend API key used by the Clever mobile app. The backend
key must include its authorization scheme (for example, `Basic ...`). These
values are stored in the Home Assistant config entry; do not commit them to
this repository or include them in logs.

## Switch behavior

Turning a switch on sends Clever's `boost` request; turning it off sends
`unboost`. The charge-point and connector IDs come from the
`chargingprofiles` response. A successful `Accepted` response updates the
switch optimistically. Clever's observed profile response does not expose boost
state, so state is not verified against the server and may be stale if changed
in the mobile app or outside Home Assistant. It starts off before Home
Assistant has recorded a state, and the last Home Assistant state is restored
after restart.

The timed `timebox-boost` action is not used by this switch; turning it on uses
the indefinite `boost` action.
