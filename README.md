# Module maintenance-window-sensors

Sensors for controlling [maintenance windows](https://docs.viam.com/operate/reference/viam-server/#maintenance-window) on Viam machines. Use these sensors to gate when viam-agent, viam-server, and configuration updates are allowed to be applied.

## Models

This module provides the following model(s):

- [`michaellee1019:maintenance-window-sensors:boolean-maintenance-window`](michaellee1019_maintenance-window-sensors_boolean-maintenance-window.md) - A simple boolean toggle sensor that enables or disables all updates via a single `updates_enabled` attribute.
- [`michaellee1019:maintenance-window-sensors:time-range-maintenance-window`](michaellee1019_maintenance-window-sensors_time-range-maintenance-window.md) - A time-based sensor that allows or blocks updates based on ISO 8601 date/time ranges.
