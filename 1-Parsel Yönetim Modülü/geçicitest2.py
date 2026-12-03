from modüller.modül1.base import FieldBase
from modüller.modül1.exceptions import InvalidFieldDataError, InvalidStatusTransitionError, FieldOccupiedError


class Deneme(FieldBase):
    TYPE_KEY = "deneme"
    def estimated_yield_kg(self): return 0.0
    def weekly_water_need_liters(self): return 700.0
    def growth_days(self): return 10
    def extra_info(self): return {}


a = Deneme("P-001", " Kuzey ", 120, "loam")
print(a, "|", repr(a), "|", a.is_empty())
a.plant("buğday")
print(a.status, a.crop_name, a.is_empty())
try:
    a.plant("arpa")
except FieldOccupiedError as e:
    print("1:", e)
try:
    a.status = "harvest_ready"
except InvalidStatusTransitionError as e:
    print("2:", e)
a.start_growing()
a.mark_harvest_ready()
print(a.harvest(), a.status, a.history)
for kotu in [0, -5, "x", True]:
    try:
        Deneme("P-002", "Ad", kotu, "loam")
    except InvalidFieldDataError as e:
        print("3:", e)
try:
    Deneme("P-003", "", 10, "loam")
except InvalidFieldDataError as e:
    print("4:", e)
print(a.to_dict())
b = Deneme.from_dict({"field_id": "P-001", "name": "Başka", "area_decare": 5, "soil_type": "clay"})
print(a == b, a < b, b < a, Deneme.get_total_created())