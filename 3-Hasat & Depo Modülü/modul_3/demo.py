from .exceptions import HarvestError
from .repository import HarvestRepository
from .service import HarvestService
from .subclasses import GrainHarvest

#Disaridan verilen hasat verileri
harvests = [{"kind": "grain", "harvest_id": 1, "field_id": 1, "crop_name": "Wheat", "amount_kg": 5000, "quality": "yuksek", "ozel_deger": 13},{"kind": "vegetable", "harvest_id": 2, "field_id": 2, "crop_name": "Tomato", "amount_kg": 800, "quality": "orta", "ozel_deger": 4},{"kind": "fruit", "harvest_id": 3, "field_id": 3, "crop_name": "Apple", "amount_kg": 1200, "quality": "orta", "ozel_deger": 75},]

#Parsel modulunun yerine gecen sahte arayuz Modul 3 digerlerini kullanmadan calissin diye
class DemoFieldGateway:
#Hasada hazir parsellerin listesi disaridan verilir
    def __init__(self, ready_fields):
        self.ready_fields = set(ready_fields)

#Parsel hasada hazir mi
    def is_harvest_ready(self, field_id):
        return field_id in self.ready_fields

#Parseli bosaltir
    def release_field(self, field_id):
        self.ready_fields.discard(field_id)
        print(f"    -> parsel {field_id} bosaltildi")

#Bolum basligi yazdirir
def section(title):
    print(f"\n=== {title} ===")

#Bir islemi calistirir hata olursa programi cokertmeden hata turunu ve mesajini yazar
def try_action(description, action):
    try:
        action()
        print(f"  [BEKLENMEDIK] {description}: hata alinmadi")
    except HarvestError as error:
        print(f"  [{type(error).__name__}] {description}: {error}")

#Modul 3 senaryosunu bastan sona calistirir
def main():
    service = HarvestService(HarvestRepository(), DemoFieldGateway(ready_fields=[1, 2, 3, 4]))
    repository = service.repository

    section("1) Hasat kaydi olusturma (hasat -> parsel bosalir)")
    wheat, tomato, apple = [service.create_harvest_record(**row) for row in harvests]
    for record in (wheat, tomato, apple):
        print(f"  {type(record).__name__}: {record.to_dict()}")

    section("2) Repository islemleri")
    print("  tum kayitlar:", [r.crop_name for r in repository.list_all()])
    print("  ID 2 ile bul:", repository.find_harvest_id(2).crop_name)
    print("  urune gore (apple):", [r.harvest_id for r in repository.find_crop("apple")])
    print("  duruma gore (recorded):", [r.harvest_id for r in repository.list_by_status("recorded")])
    print("  parsele gore (3):", [r.crop_name for r in repository.filter_by_field(3)])

    section("3) Depoya alma")
    for record in (wheat, tomato, apple):
        service.store(record)
    print("  depodaki toplam:", service.stored_total_amount(), "kg")
    print("  depodaki kayitlar:", [r.crop_name for r in repository.list_by_status("stored")])

    section("4) Cok bicimlilik: her tur kendi kuralini uygular")
    print("  kalite raporu:", service.quality_report())
    print("  net miktarlar:", [(r.crop_name, round(r.calculate_net_amount(), 1)) for r in repository.list_all()])
    print("  toplam net:", round(service.total_amount(), 1), "kg")
    print("  bozulma riskleri:", [(r.crop_name, round(r.spoilage_risk(), 2)) for r in repository.list_all()])
    print("  riskli (>= 0.5):", [r.crop_name for r in service.at_risk_records(0.5)])
    print("  kaliteler olcume gore yeniden belirlendi:", [(r.crop_name, r.quality) for r in (service.reassess_quality(r.harvest_id) for r in repository.list_all())])

    section("5) Bozulan urun")
    service.spoiled(tomato)
    print("  bozulan toplam:", service.spoiled_total_amount(), "kg")
    print("  depodaki toplam:", service.stored_total_amount(), "kg")

    section("6) Depodan cikis (stok kontrolu)")
    print("  6000 kg yeterli mi?", service.has_enough_stock(1, 6000))
    service.sell_stock(1, 2000)
    print("  2000 kg cikistan sonra kalan:", wheat.remaining_kg)
    try_action("fazla cikis", lambda: service.sell_stock(1, 4000))
    service.sell_stock(1, 3000)
    print("  tum stok cikinca durum:", wheat.status, "| satilan toplam:", service.sold_total_amount(), "kg")

    section("7) Hata yonetimi (program cokmeden devam eder)")
    try_action("negatif miktar", lambda: service.create_harvest_record("grain", 10, 4, "Barley", -5, "dusuk", 10))
    try_action("gecersiz kalite", lambda: service.create_harvest_record("grain", 10, 4, "Barley", 50, "cok iyi", 10))
    try_action("bilinmeyen tur", lambda: service.create_harvest_record("seed", 10, 4, "Sesame", 50, "dusuk", 1))
    try_action("hazir olmayan parsel", lambda: service.create_harvest_record("grain", 10, 1, "Barley", 50, "dusuk", 10))
    try_action("ayni ID ile kayit", lambda: service.create_harvest_record("grain", 1, 4, "Barley", 50, "dusuk", 10))
    try_action("olmayan kayit", lambda: service.get_record(99))
    try_action("satilmis urunu depoya alma", lambda: service.store(wheat))
    try_action("bozulmus urunu satma", lambda: service.sell_stock(2, 10))

    section("8) Raporlar ve yardimci metotlar")
    print("  parsel 1 verimi:", service.yield_per_plot(1, area_decare=50))
    print("  dusuk kalite:", [r.crop_name for r in service.quality_list("dusuk")])
    print("  5000 kg =", service.kg_to_ton(5000), "ton")

    section("9) Sozluk donusumu ve from_records")
    copy = GrainHarvest.from_dict(wheat.to_dict())
    new_repository = HarvestRepository.from_records([copy, apple.from_dict(apple.to_dict())])
    print("  yeni repository:", [(r.crop_name, r.status) for r in new_repository.list_all()])

    section("10) Islem gecmisi ve depo ozeti")
    print("  bugday islem gecmisi:", service.get_harvest_history(1))
    print("  depo ozeti:", service.warehouse_summary())

if __name__ == "__main__":
    main()