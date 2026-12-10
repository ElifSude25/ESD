from exceptions import HarvestError
from repository import HarvestRepository
from service import HarvestService
from subclasses import GrainHarvest

#Disaridan verilen hasat verileri
HARVEST_ROWS = [{"kind": "grain", "harvest_id": 1, "field_id": 1, "crop": "Wheat", "amount_kg": 5000, "quality": "yuksek", "ozel_deger": 13},{"kind": "vegetable", "harvest_id": 2, "field_id": 2, "crop": "Tomato", "amount_kg": 800, "quality": "orta", "ozel_deger": 4},{"kind": "fruit", "harvest_id": 3, "field_id": 3, "crop": "Apple", "amount_kg": 1200, "quality": "orta", "ozel_deger": 75},]
