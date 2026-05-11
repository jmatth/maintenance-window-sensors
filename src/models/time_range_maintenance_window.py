from datetime import datetime, timezone
from typing import Any, ClassVar, Dict, List, Mapping, Optional, Sequence, Tuple

from typing_extensions import Self
from viam.components.sensor import *
from viam.proto.app.robot import ComponentConfig
from viam.proto.common import Geometry, ResourceName
from viam.resource.base import ResourceBase
from viam.resource.easy_resource import EasyResource
from viam.resource.types import Model, ModelFamily
from viam.utils import SensorReading, ValueTypes

ALLOWED_KEY = "allowed_time_ranges"
DISALLOWED_KEY = "disallowed_time_ranges"
MAINTENANCE_ALLOWED_KEY = "maintenance_allowed"

TimeRange = Tuple[Optional[datetime], Optional[datetime]]


def parse_iso8601(value: str) -> datetime:
    """Parse an ISO 8601 date or datetime string into a timezone-aware UTC datetime."""
    text = value.strip().replace("Z", "+00:00")
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def parse_interval(value: str) -> TimeRange:
    """Parse an ISO 8601 interval string (e.g. '2026-03-01/2026-04-01').

    Use '..' for open-ended bounds: '../2026-04-01' or '2026-03-01/..'.
    """
    parts = value.split("/")
    if len(parts) != 2:
        raise ValueError(
            f"Invalid interval '{value}': expected exactly one '/' separator"
        )

    raw_start, raw_end = [p.strip() for p in parts]

    start: Optional[datetime] = None
    end: Optional[datetime] = None

    if raw_start and raw_start != "..":
        start = parse_iso8601(raw_start)
    if raw_end and raw_end != "..":
        end = parse_iso8601(raw_end)

    if start is None and end is None:
        raise ValueError(
            f"Invalid interval '{value}': at least one of start or end must be a date"
        )

    return start, end


def is_within_range(now: datetime, time_range: TimeRange) -> bool:
    start, end = time_range
    if start is not None and now < start:
        return False
    if end is not None and now > end:
        return False
    return True


def _validate_interval_list(config_fields, key: str) -> None:
    if key not in config_fields:
        return
    for i, item in enumerate(config_fields[key].list_value.values):
        raw = item.string_value
        if not raw:
            raise ValueError(f"{key}[{i}]: must be a non-empty string")
        try:
            parse_interval(raw)
        except ValueError as e:
            raise ValueError(f"{key}[{i}]: {e}")


def _extract_interval_list(config_fields, key: str) -> List[TimeRange]:
    if key not in config_fields:
        return []
    return [
        parse_interval(item.string_value)
        for item in config_fields[key].list_value.values
        if item.string_value
    ]


class TimeRangeMaintenanceWindow(Sensor, EasyResource):
    MODEL: ClassVar[Model] = Model(
        ModelFamily("michaellee1019", "maintenance-window-sensors"),
        "time-range-maintenance-window",
    )

    allowed_time_ranges: List[TimeRange] = []
    disallowed_time_ranges: List[TimeRange] = []

    @classmethod
    def new(
        cls, config: ComponentConfig, dependencies: Mapping[ResourceName, ResourceBase]
    ) -> Self:
        sensor = super().new(config, dependencies)
        sensor.reconfigure(config, dependencies)
        return sensor

    @classmethod
    def validate_config(
        cls, config: ComponentConfig
    ) -> Tuple[Sequence[str], Sequence[str]]:
        fields = config.attributes.fields
        has_allowed = ALLOWED_KEY in fields and len(fields[ALLOWED_KEY].list_value.values) > 0
        has_disallowed = DISALLOWED_KEY in fields and len(fields[DISALLOWED_KEY].list_value.values) > 0

        if has_allowed and has_disallowed:
            raise ValueError(
                f"Only one of '{ALLOWED_KEY}' or '{DISALLOWED_KEY}' may be configured, not both"
            )
        if not has_allowed and not has_disallowed:
            raise ValueError(
                f"At least one of '{ALLOWED_KEY}' or '{DISALLOWED_KEY}' must be provided"
            )

        _validate_interval_list(fields, ALLOWED_KEY)
        _validate_interval_list(fields, DISALLOWED_KEY)

        return [], []

    def reconfigure(
        self, config: ComponentConfig, dependencies: Mapping[ResourceName, ResourceBase]
    ) -> None:
        fields = config.attributes.fields
        self.allowed_time_ranges = _extract_interval_list(fields, ALLOWED_KEY)
        self.disallowed_time_ranges = _extract_interval_list(fields, DISALLOWED_KEY)
        self.logger.info(
            "allowed_time_ranges=%s, disallowed_time_ranges=%s",
            self.allowed_time_ranges,
            self.disallowed_time_ranges,
        )

    async def get_readings(
        self,
        *,
        extra: Optional[Mapping[str, Any]] = None,
        timeout: Optional[float] = None,
        **kwargs
    ) -> Mapping[str, SensorReading]:
        now = datetime.now(timezone.utc)

        maintenance_allowed = True

        if self.allowed_time_ranges:
            maintenance_allowed = any(
                is_within_range(now, r) for r in self.allowed_time_ranges
            )

        if maintenance_allowed and self.disallowed_time_ranges:
            if any(is_within_range(now, r) for r in self.disallowed_time_ranges):
                maintenance_allowed = False

        return {MAINTENANCE_ALLOWED_KEY: maintenance_allowed}

    async def do_command(
        self,
        command: Mapping[str, ValueTypes],
        *,
        timeout: Optional[float] = None,
        **kwargs
    ) -> Mapping[str, ValueTypes]:
        raise NotImplementedError()

    async def get_geometries(
        self, *, extra: Optional[Dict[str, Any]] = None, timeout: Optional[float] = None
    ) -> Sequence[Geometry]:
        raise NotImplementedError()
