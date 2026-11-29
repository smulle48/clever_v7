# Clever Home Assistant integration

This custom integration creates four charging action buttons for each
charge-point connector returned by Clever's charging-profiles API.

## Installation

Copy `custom_components/clever` into the `custom_components` directory of your
Home Assistant configuration, restart Home Assistant, then add **Clever** from
**Settings > Devices & services**.

The config flow asks only for the Clever account email and password. The
Firebase and backend client keys are bundled from the app's requests. Your
account credentials are stored in the Home Assistant config entry; do not
include them in logs.

## Buttons

Each connector has **Unboost**, **Boost**, **Timebox boost (60 min)**, and
**Timebox boost (180 min)** buttons. The timeboxed buttons send
`timebox-boost` with the selected duration in minutes. Clever manages the
single active charging mode; pressing another action sends that new mode to
Clever. These are momentary buttons, so Home Assistant does not show which mode
is currently active. Clever's profile response does not expose that state.
