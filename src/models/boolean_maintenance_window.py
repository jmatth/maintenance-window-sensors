from typing import Any, ClassVar, Dict, Mapping, Optional, Sequence, Tuple

from typing_extensions import Self
from viam.components.sensor import *
from viam.proto.app.robot import ComponentConfig
from viam.proto.common import Geometry, ResourceName
from viam.resource.base import ResourceBase
from viam.resource.easy_resource import EasyResource
from viam.resource.types import Model, ModelFamily
from viam.utils import SensorReading, ValueTypes

UPDATES_ENABLED_KEY = "updates_enabled"
MAINTENANCE_ALLOWED_KEY = "maintenance_allowed"


class BooleanMaintenanceWindow(Sensor, EasyResource):
    MODEL: ClassVar[Model] = Model(
        ModelFamily("michaellee1019", "maintenance-window-sensors"),
        "boolean-maintenance-window",
    )

    updates_enabled: bool = True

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
        updates_enabled = config.attributes.fields[UPDATES_ENABLED_KEY]
        if updates_enabled.HasField("bool_value"):
            return [], []
        raise ValueError(
            f"'{UPDATES_ENABLED_KEY}' must be a boolean (true or false)"
        )

    def reconfigure(
        self, config: ComponentConfig, dependencies: Mapping[ResourceName, ResourceBase]
    ) -> None:
        self.updates_enabled = config.attributes.fields[UPDATES_ENABLED_KEY].bool_value
        self.logger.info(
            "maintenance_allowed=%s (updates_enabled=%s)",
            self.updates_enabled,
            self.updates_enabled,
        )

    async def get_readings(
        self,
        *,
        extra: Optional[Mapping[str, Any]] = None,
        timeout: Optional[float] = None,
        **kwargs
    ) -> Mapping[str, SensorReading]:
        return {MAINTENANCE_ALLOWED_KEY: self.updates_enabled}

    async def do_command(
        self,
        command: Mapping[str, ValueTypes],
        *,
        timeout: Optional[float] = None,
        **kwargs
    ) -> Mapping[str, ValueTypes]:
        if command["cmd"] == "toggle":
            self.updates_enabled = not self.updates_enabled
        else:
            raise NotImplementedError()

    async def get_geometries(
        self, *, extra: Optional[Dict[str, Any]] = None, timeout: Optional[float] = None
    ) -> Sequence[Geometry]:
        raise NotImplementedError()
