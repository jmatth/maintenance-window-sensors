# Model michaellee1019:maintenance-window-sensors:boolean-maintenance-window

A sensor that controls the [maintenance window](https://docs.viam.com/operate/reference/viam-server/#maintenance-window) for a machine using a simple boolean toggle. When `updates_enabled` is `true`, the sensor reports that maintenance is allowed and updates (viam-agent, viam-server, and configuration) will proceed normally. When `false`, all updates are disabled until the attribute is changed back.

## Configuration

```json
{
  "updates_enabled": <boolean>
}
```

### Attributes

| Name              | Type    | Inclusion | Description                                                                 |
|-------------------|---------|-----------|-----------------------------------------------------------------------------|
| `updates_enabled` | boolean | Required  | `true` to allow updates (maintenance allowed), `false` to disable updates. |

### Example Configuration

```json
{
  "updates_enabled": true
}
```

## Machine Maintenance Window Configuration

After configuring this sensor, add a maintenance window to your machine's JSON configuration referencing this sensor:

```json
{
  "maintenance": {
    "sensor_name": "rdk:component:sensor/<your-sensor-name>",
    "maintenance_allowed_key": "maintenance_allowed"
  }
}
```

Replace `<your-sensor-name>` with the name you gave this sensor component.
