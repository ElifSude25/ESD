from datetime import date, timedelta
from modüller.modül1.repository import FieldRepository
from modüller.modül1.service import FieldService
from modüller.modül1.exceptions import FieldError, InvalidFieldDataError

veriler = [
    {"type": "grain", "field_id": "P-001", "name": "Kuzey Tarla", "area_decare": 120, "soil_type": "loam", "grain_type": "buğday"},
    {"type": "vegetable", "field_id": "P-002", "name": "Dere Kenarı", "area_decare": 15.5, "soil_type": "silt", "irrigation_frequency": 4},
    {"type": "orchard", "field_id": "P-003", "name": "Elma Bahçesi", "area_decare": 40, "soil_type": "clay", "tree_count": 300},
    {"type": "grain", "field_id": "P-004", "name": " Güney Tarla ", "area_decare": 80, "soil_type": "sandy", "grain_type": "arpa"},
    {"type": "vegetable", "field_id": "P-005", "name": "Sera Önü", "area_decare": -5, "soil_type": "loam", "irrigation_frequency": 3},
    {"type": "orchard", "field_id": "P-006", "name": "Kayısılık", "area_decare": 25, "soil_type": "mars", "tree_count": 120},
    {"type": "grain", "field_id": "P-001", "name": "Kopya", "area_decare": 10, "soil_type": "loam", "grain_type": "arpa"},
    {"field_id": "P-007"},
]
repo = FieldRepository()
servis, hatalar = FieldService.from_data(repo, veriler)
print(len(repo), len(hatalar))
for veri, mesaj in hatalar:
    print(veri.get("field_id"), "->", mesaj)
print(servis.get_field("P-001"))

bugun = date.today()
servis.plant_crop("P-001", "Buğday", bugun - timedelta(days=10))
servis.plant_crop("P-002", "Domates", bugun - timedelta(days=100))
servis.plant_crop("P-003", "Elma")
print([p.field_id for p in servis.list_irrigable()], servis.total_planted_area())
print([p.field_id for p in servis.list_by_crop("elma")])

denemeler = (
    ("dolu ekim", lambda: servis.plant_crop("P-001", "Arpa")),
    ("boş sulama", lambda: servis.ensure_irrigable("P-004")),
    ("hazır değil", lambda: servis.harvest_field("P-001")),
    ("dolu silme", lambda: servis.remove_field("P-001")),
    ("olmayan", lambda: servis.get_field("X")),
    ("atlama", lambda: servis.update_status("P-004", "growing")),
    ("ürünsüz ekili", lambda: servis.update_status("P-004", "planted")),
    ("boşta ilerlet", lambda: servis.advance_status("P-004")),
    ("bilinmeyen tür", lambda: FieldService.field_class_for("mars")),
)
for ad, deneme in denemeler:
    try:
        deneme()
        print("HATA: reddedilmedi:", ad)
    except FieldError as hata:
        print(ad, "->", type(hata).__name__)

print(servis.update_statuses_by_date())
print([p.field_id for p in servis.list_harvest_ready()])
print(servis.harvest_field("P-002"))
print(servis.get_field("P-002").status, servis.total_planted_area())
print(servis.advance_status("P-001").status)
try:
    servis.advance_status("P-001")
except FieldError as hata:
    print("hazır parsel ilerletilemez:", type(hata).__name__)
print(servis.total_estimated_yield())
print([p.field_id for p in servis.largest_fields(2)], [p.field_id for p in servis.search_by_name("tarla")])
try:
    servis.largest_fields(0)
except InvalidFieldDataError as hata:
    print("count:", hata)
print(FieldService.format_area(1234.5), "|", FieldService.format_area(120), "|", FieldService.percent(40, 160), FieldService.percent(1, 0), FieldService.percent(1, 3))
print(servis.remove_field("P-004").field_id, len(repo))
try:
    FieldService(None)
except ValueError:
    print("repository None reddedildi")