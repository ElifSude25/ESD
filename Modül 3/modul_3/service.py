from .subclasses import FruitHarvest, VegetableHarvest, GrainHarvest
from .exceptions import DataError, NonexistentHarvestError, FieldNotReadyError, StatusTransitionError

#Hasat kayıtları servis sınıfı
class HarvestService:
    harvest_types={"grain": GrainHarvest, "vegetable": VegetableHarvest, "fruit": FruitHarvest}
    def __init__(self, repository, field_gateway=None):
        self.repository = repository
        self.field_gateway = field_gateway

#Verilen türe göre yeni hasat oluşturur.
    def create_harvest_record(self, kind, harvest_id, field_id, crop_name, amount_kg, quality,ozel_deger, status="recorded"):
        harvest_class = self.harvest_types.get(kind)
        if harvest_class is None:
            raise DataError(f"Unknown harvest type: {kind}")
        record = harvest_class(harvest_id, field_id, crop_name, amount_kg, quality, ozel_deger, status)
        if self.field_gateway is not None and not self.field_gateway.is_harvest_ready(field_id):
            raise FieldNotReadyError(f"Field is not ready for harvest: {field_id}")
        self.repository.add(record)
        if self.field_gateway is not None:
            self.field_gateway.release_field(field_id)
        return record

#Hasat kaydını depoya alır.
    def store(self, kayit):
        if kayit is not None:
            kayit.update_status("stored")

#Kayıtlı hasatların toplam miktarını döndürür.
    def total_amount(self):
        toplam= 0
        for kayit in self.repository.list_all():
            toplam += kayit.calculate_net_amount()
        return toplam

#Toplam bozulmuş hasat miktarı.
    def spoiled_total_amount(self):
        toplam = 0
        for kayit in self.repository.list_by_status("spoiled"):
            toplam += kayit.remaining_kg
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
        for kayit in self.repository.list_all():
            toplam += kayit.sold_kg
        return toplam

#Depodaki toplam miktar
    def stored_total_amount(self):
        toplam = 0
        for kayit in self.repository.list_by_status("stored"):
            toplam += kayit.remaining_kg
        return toplam

#harvest_id ile kaydi getirir
    def get_record(self,harvest_id):
        record = self.repository.find_harvest_id(harvest_id)
        if record is None:
            raise NonexistentHarvestError(f"Hasat bulunamadi:{harvest_id}")
        return record

#depoda yeterli miktar var mi kontorlu
    def has_enough_stock(self, harvest_id, amount_kg):
        record = self.get_record(harvest_id)
        return record.status == "stored" and amount_kg<=record.remaining_kg

#istenilen miktar depodan cıkarilir
    def sell_stock(self, harvest_id,amount_kg):
        self.get_record(harvest_id).withdraw(amount_kg)

#Her turun kendi hesabiyla kalite raporu
    def quality_report(self):
        return [(r.harvest_id, r.evaluate_quality()) for r in self.repository.list_all()]

#Kalitenin yeniden olcumu
    def reassess_quality(self, harvest_id):
        record = self.get_record(harvest_id)
        record.quality = record.evaluate_quality()
        return record

#Maksimum bozulma riski degerini gecenleri listeler
    def at_risk_records(self, threshold=0.5):
        if not 0 <= threshold <= 1:
            raise DataError("Sinir degeri 0 vw 1 arasinda olmali")
        result = []
        for record in self.repository.list_by_status("stored"):
            if record.spoilage_risk() >= threshold:
                result.append(record)
        return result

#kilogrami tona cevirme
    @staticmethod
    def kg_to_ton(kg):
        return kg/1000

#Dekar basina verim
    @staticmethod
    def yield_per_decare(total_kg, area_decare):
        if area_decare <= 0:
            raise DataError("Alan 0 dan buyuk olmali")
        return total_kg/area_decare

#Depodaki urunlerin miktar, kalite ve tur bazli ozet raporunu uretir
    def warehouse_summary(self):
        stored = self.repository.list_by_status("stored")
        by_quality = {"yuksek": 0, "orta": 0, "dusuk": 0}
        by_type = {}
        gross_kg = 0
        net_kg = 0
        for record in stored:
            gross_kg += record.remaining_kg
            ratio = record.remaining_kg / record.amount_kg
            net_kg += record.calculate_net_amount() * ratio
            by_quality[record.quality] += record.remaining_kg
            type_name = type(record).__name__
            by_type[type_name] = round(by_type.get(type_name, 0) + record.remaining_kg, 6)
        return {"stored_count": len(stored), "gross_kg": round(gross_kg, 6), "net_kg": round(net_kg, 6), "by_quality": by_quality, "by_type": by_type}

#Belirli bir hasat kaydinin islem gecmisini dondurur
    def get_harvest_history(self, harvest_id):
        return self.get_record(harvest_id).get_history()    

    #Brut ve net miktar arasindaki toplam fire kaybini hesaplar
    def total_loss_amount(self):
        gross = sum(r.amount_kg for r in self.repository.list_all())
        net = self.total_amount()
        return round(gross - net, 6)

#Depodaki urunler arasindan bozulma riski en yuksek kaydi dondurur
    def highest_risk_record(self):
        stored = self.repository.list_by_status("stored")
        if not stored:
            return None
        return max(stored, key=lambda record: record.spoilage_risk())

#Verilen hasat ID listesindeki kayitlari toplu olarak depoya alir
    def store_batch(self, harvest_ids):
        stored_records = []
        for harvest_id in harvest_ids:
            record = self.get_record(harvest_id)
            self.store(record)
            stored_records.append(record)
        return stored_records

    #Belirli bir urun adi icin toplam uretim, kalan stok ve satis ozetini dondurur
    def crop_summary(self, crop_name):
        records = self.repository.find_crop(crop_name)
        total_kg = sum(r.amount_kg for r in records)
        remaining_kg = sum(r.remaining_kg for r in records if r.status == "stored")
        sold_kg = sum(r.sold_kg for r in records)
        return {"crop_name": str(crop_name).strip(), "record_count": len(records), "total_kg": round(total_kg, 6), "remaining_kg": round(remaining_kg, 6), "sold_kg": round(sold_kg, 6)}

#Henuz depoya alinmamis bir hasat kaydinin parsel numarasini gunceller
    def transfer_field_record(self, harvest_id, new_field_id):
        if isinstance(new_field_id, bool) or not isinstance(new_field_id, int) or new_field_id <= 0:
            raise DataError("Parsel numarasi pozitif tam sayi olmali")
        record = self.get_record(harvest_id)
        if record.status != "recorded":
            raise StatusTransitionError("Sadece kayitli durumdaki hasatlarin parseli degistirilebilir")
        record.field_id = new_field_id
        return record