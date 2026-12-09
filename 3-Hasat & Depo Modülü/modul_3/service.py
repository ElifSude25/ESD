from subclasses import FruitHarvest, VegetableHarvest, GrainHarvest
from exceptions import DataError

#Hasat kayıtları servis sınıfı
class HarvestService:

    def __init__(self, repository, field_gateway=None):
        self.repository = repository
        self.field_gateway = field_gateway

#Verilen türe göre yeni hasat oluşturur.
    def create_harvest_record(self, tur, harvest_id, field_id, crop, amount_kg, quality,ozel_deger, status="recorded"):
        if tur == "grain":
            hasat = GrainHarvest(harvest_id, field_id, crop, amount_kg, quality, ozel_deger, status)
        elif tur == "vegetable":
            hasat = VegetableHarvest(harvest_id, field_id, crop, amount_kg, quality, ozel_deger, status)
        elif tur == "fruit":
            hasat = FruitHarvest(harvest_id, field_id, crop, amount_kg, quality, ozel_deger, status)
        else:
            raise DataError(f"Bilinmeyen hasat turu:{tur}")
        self.repository.add(hasat)
        if self.field_gateway is not None:
            self.field_gateway.release_field(field_id)
        return hasat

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
    def yield_per_plot(self, field_id):
        pass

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

