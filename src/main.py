import asyncio
from viam.module.module import Module
from models.boolean_maintenance_window import BooleanMaintenanceWindow
from models.time_range_maintenance_window import TimeRangeMaintenanceWindow


if __name__ == '__main__':
    asyncio.run(Module.run_from_registry())
