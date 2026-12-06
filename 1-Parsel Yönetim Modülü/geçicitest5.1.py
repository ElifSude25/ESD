from modüller.modül1.fields import GrainField
from modüller.modül1.repository import FieldRepository
from modüller.modül1.service import FieldService
from modüller.modül1.exceptions import InvalidFieldDataError

repo = FieldRepository()
servis = FieldService(repo)
print(servis.field_class_for("grain").__name__, FieldService.field_class_for("orchard").__name__)
try:
    FieldService.field_class_for("mars")
    print("HATA: reddedilmedi")
except InvalidFieldDataError as hata:
    print("tür:", hata)
try:
    FieldService(None)
    print("HATA: reddedilmedi")
except ValueError as hata:
    print("None reddedildi:", hata)
g = GrainField("G-1", "Kuzey", 100, "loam", "buğday")
print(servis.add_field(g) is g, len(repo))
try:
    servis.add_field("metin")
    print("HATA: reddedilmedi")
except InvalidFieldDataError as hata:
    print("parsel değil:", hata)

from modüller.modül1.repository import FieldRepository
from modüller.modül1.service import FieldService

repo = FieldRepository()
servis, hatalar = FieldService.from_data(repo, [
    {"type": "grain", "field_id": "P-001", "name": "Kuzey Tarla", "area_decare": 120, "soil_type": "loam", "grain_type": "buğday"},
    {"type": "vegetable", "field_id": "P-005", "name": "Sera", "area_decare": -5, "soil_type": "loam", "irrigation_frequency": 3},
    {"field_id": "P-007"},
])
print(len(repo), len(hatalar))
for veri, mesaj in hatalar:
    print(veri.get("field_id"), "->", mesaj)
print(servis.get_field("P-001").name)
print(servis.remove_field("P-001").field_id, len(repo))