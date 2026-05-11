# Model michaellee1019:maintenance-window-sensors:time-range-maintenance-window

A sensor that controls the [maintenance window](https://docs.viam.com/operate/reference/viam-server/#maintenance-window) for a machine using ISO 8601 date/time ranges. Configure either `allowed_time_ranges` or `disallowed_time_ranges` (not both) to control when updates are permitted.

## Configuration

```json
{
  "allowed_time_ranges": [
    "<start>/<end>"
  ]
}
```

or

```json
{
  "disallowed_time_ranges": [
    "<start>/<end>"
  ]
}
```

Each entry is an [ISO 8601 time interval](https://en.wikipedia.org/wiki/ISO_8601#Time_intervals) string with a `/` separating the start and end. Use `..` for open-ended bounds.

### Attributes

| Name                    | Type            | Inclusion | Description                                                                                          |
|-------------------------|-----------------|-----------|------------------------------------------------------------------------------------------------------|
| `allowed_time_ranges`   | array of string | Optional* | ISO 8601 interval strings during which maintenance is allowed.                                       |
| `disallowed_time_ranges`| array of string | Optional* | ISO 8601 interval strings during which maintenance is blocked.                                       |

\* Exactly one of `allowed_time_ranges` or `disallowed_time_ranges` must be provided. They cannot be combined in the same configuration.

### Interval Format

Each string uses the format `<start>/<end>` where start and end are ISO 8601 dates or datetimes. Use `..` to leave one side open-ended.

| Format | Example | Meaning |
|--------|---------|---------|
| Start and end | `2026-03-01/2026-04-01` | Fixed window from March 1 to April 1 |
| With time | `2026-03-01T02:00:00Z/2026-03-01T06:00:00Z` | 2:00 AM to 6:00 AM UTC on March 1 |
| Open start | `../2026-04-01` | Everything up to April 1 |
| Open end | `2026-03-01/..` | Everything from March 1 onward |

Dates without a time component (e.g. `2026-03-01`) are treated as midnight UTC. Naive datetimes (without timezone offset) are assumed UTC.

### Logic

- If `allowed_time_ranges` is configured: maintenance is allowed **only** when the current time falls within at least one range.
- If `disallowed_time_ranges` is configured: maintenance is allowed **unless** the current time falls within any range.

### Example Configurations

Allow updates only during a specific window:

```json
{
  "allowed_time_ranges": [
    "2026-03-01T02:00:00Z/2026-03-01T06:00:00Z"
  ]
}
```

Block updates during a known production period:

```json
{
  "disallowed_time_ranges": [
    "2026-12-20/2027-01-05"
  ]
}
```

Block all updates until a future date:

```json
{
  "disallowed_time_ranges": [
    "../2026-06-01"
  ]
}
```

Allow updates only after a certain date:

```json
{
  "allowed_time_ranges": [
    "2026-06-01/.."
  ]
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
