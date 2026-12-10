from subclasses import FruitHarvest, VegetableHarvest, GrainHarvest
from exceptions import DataError, NonexistentHarvestError, FieldNotReadyError

#Hasat kayıtları servis sınıfı
class HarvestService:
    harvest_types={"grain": GrainHarvest, "vegetable": VegetableHarvest, "fruit": FruitHarvest}
    def __init__(self, repository, field_gateway=None):
        self.repository = repository
        self.field_gateway = field_gateway

#Verilen türe göre yeni hasat oluşturur.
    def create_harvest_record(self, kind, harvest_id, field_id, crop, amount_kg, quality,ozel_deger, status="recorded"):
        harvest_class = self.HARVEST_TYPES.get(kind)
        if harvest_class is None:
            raise DataError(f"Unknown harvest type: {kind}")
        record = harvest_class(harvest_id, field_id, crop, amount_kg, quality, ozel_deger, status)
        if self.field_gateway is not None and not self.field_gateway.is_harvest_ready(field_id):
            raise FieldNotReadyError(f"Field is not ready for harvest: {field_id}")
        self.repository.add(record)
        if self.field_gateway is not None:
            self.field_gateway.release_field(field_id)
        return record

#Hasat kaydını depoya alır.
    def store(self, kayit):
        if kayit is not None:
            self.update_status(kayit)

#Kayıtlı hasatların toplam miktarını döndürür.
    def total_amount(self):
        toplam= 0
        for kayit in self.repository.list_all():
            toplam += kayit.amount_kg
        return toplam

#Toplam bozulmuş hasat miktarı.
    def spoiled_total_amount(self):
        toplam = 0
        for kayit in self.repository.list_by_status("spoiled"):
            toplam += kayit.amount_kg
        return toplam

#Bozulmus hasatları işaretler.
    def spoiled(self, kayit):
        if kayit is not None:
            kayit.status = "spoiled"

#Kaliteye göre ürün listeleme.
    def quality_list(self, quality):
        liste = []
        for kayit in self.repository.list_all():
            if kayit.quality==quality:
                liste.append(kayit)
        return liste

#Parsele göre verim raporu üretme
    def yield_per_plot(self, field_id, area_decare):
        records = self.repository.field_id_list(field_id)
        total = sum(r.amount_kg for r in records)
        return {"field_id": field_id, "record_count": len(records), "total_kg": total, "kg_per_decare": self.yield_per_decare(total, area_decare)}

#Satılmıs ürün işaretleme
    def sold(self, kayit):
        if kayit is not None:
            kayit.status = "sold"

#Satılmış toplam ürün miktarı
    def sold_total_amount(self):
        toplam = 0
        for kayit in self.repository.list_by_status("sold"):
            toplam += kayit.amount_kg
        return toplam

    def stored_total_amount(self):
        toplam = 0
        for kayit in self.repository.list_by_status("stored"):
            toplam += kayit.amount_kg
        return toplam

    def get_record(self,harvest_id):
        record = self.repository.find_harvest_id(harvest_id)
        if record in None:
            raise NonexistentHarvestError(f"Hasat bulunamadi:{harvest_id}")
        return record

    def has_enough_stock(self, harvest_id, amount_kg):
        record = self.get_record(harvest_id)
        return record.status == "stored" and amount_kg<=record.remaining_kg

    def sell_stock(self, harvest_id,amount_kg):
        self.get_record(harvest_id).witdraw(amount_kg)

    def quality_report(self):
        return [(r.harvest_id, r.evaluate_quality()) for r in self.repository.list_all()]

    def reasses_quality(self, harvest_id):
        record = self.get_record(harvest_id)
        record.quality = record.evaluate_quality()
        return record

    def at_risk_records(self, threshold=0.5):
        if not 0 <= threshold <= 1:
            raise NonexistentHarvestError("Sinir degeri 0 vw 1 arasinda olmali")
        result = []
        for record in self.repository.list_by_status("stored"):
            if record.spoilage_risk() >= threshold:
                result.append(record)
        return result

    @staticmethod
    def kg_to_ton(kg):
        return kg/1000

    @staticmethod
    def yield_per_decare(total_kg, area_decare):
        if area_decare <= 0:
            raise DataError("Alan 0 dan buyuk olmali")
        return total_kg/area_decare