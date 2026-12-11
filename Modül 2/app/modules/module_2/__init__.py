#Sulama yonetim modulu
from app.modules.module_2.base import IrrigationPlanBase
from app.modules.module_2.implementations import (
    DripIrrigation ,
    FloodIrrigation ,
    IrrigationPlanBase ,
    SprinklerIrrigation,
)
from app.modules.module_2.repository import IrrigationPlanRepository
