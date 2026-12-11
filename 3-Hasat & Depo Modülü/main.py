from modul_3.repository import HarvestRepository
from modul_3.service import HarvestService
from modul_3.exceptions import HarvestError

#Ortak main dosyasindaki Parsel modulunu Modül 3'e baglayan arayuz
class FieldIntegrationBridge:
    def __init__(self, field_service=None, ready_fields=None):
        self.field_service = field_service
        self.ready_fields = set(ready_fields or [])

#Parselin hasada hazir olup olmadigini kontrol eder
    def is_harvest_ready(self, field_id):
        if self.field_service is not None:
            field = self.field_service.get_field(field_id)
            return getattr(field, "status", None) == "harvest_ready"
        return field_id in self.ready_fields

#Hasat alindiktan sonra parseli bosa cikarir
    def release_field(self, field_id):
        if self.field_service is not None:
            if hasattr(self.field_service, "release_field"):
                self.field_service.release_field(field_id)
            else:
                field = self.field_service.get_field(field_id)
                field.status = "empty"
        else:
            self.ready_fields.discard(field_id)

#Modül 3 entegrasyon akisini calistirir ve servis nesnesini dondurur
def main(field_service=None):
    print("\n--- MODUL 3: HASAT & DEPO ENTEGRASYONU ---")
    gateway = FieldIntegrationBridge(field_service=field_service, ready_fields=[1, 2, 3])
    harvest_service = HarvestService(HarvestRepository(), gateway)

    harvest_inputs = [
        {"kind": "grain", "harvest_id": 101, "field_id": 1, "crop_name": "Bugday", "amount_kg": 4500, "quality": "yuksek", "ozel_deger": 12},
        {"kind": "vegetable", "harvest_id": 102, "field_id": 2, "crop_name": "Domates", "amount_kg": 1200, "quality": "orta", "ozel_deger": 6},
        {"kind": "fruit", "harvest_id": 103, "field_id": 3, "crop_name": "Elma", "amount_kg": 2000, "quality": "yuksek", "ozel_deger": 74},
    ]

    #1. Hasada hazir parsellerden hasat alinir ve parseller bosa cikarilir
    created_records = []
    for item in harvest_inputs:
        record = harvest_service.create_harvest_record(**item)
        created_records.append(record)
        print(f"Hasat alindi: {record.crop_name} ({record.amount_kg} kg) -> Parsel {record.field_id} bosa cikarildi")

    #2. Hazir olmayan/bosaltilmis parselden tekrar hasat alma engellenir
    try:
        harvest_service.create_harvest_record("grain", 104, 1, "Arpa", 1000, "orta", 14)
    except HarvestError as error:
        print(f"Entegrasyon kontrolu ({type(error).__name__}): {error}")

    #3. Alinan hasatlar depoya yerlestirilir ve depo ozeti alinir
    for record in created_records:
        harvest_service.store(record)

    summary = harvest_service.warehouse_summary()
    print(f"Depoya alinan toplam brut: {summary['gross_kg']} kg | Net: {summary['net_kg']} kg")
    print(f"Kalite dagilimi: {summary['by_quality']}")
    return harvest_service

if __name__ == "__main__":
    main()