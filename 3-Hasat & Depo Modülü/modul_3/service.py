from subclasses import FruitHarvest, VegetableHarvest, GrainHarvest

#Hasat kayıtları servis sınıfı
class HarvestService:

    def __init__(self, repository):
        self.repository = repository

#Verilen türe göre yeni hasat oluşturur.
    def hasat_kaydi_olustur(self, tur, harvest_id, field_id, crop, amount_kg, quality,ozel_deger, status="recorded"):
        if tur == "grain":
            return GrainHarvest(harvest_id, field_id, crop, amount_kg, quality, ozel_deger, status)
        elif tur == "vegetable":
            return VegetableHarvest(harvest_id, field_id, crop, amount_kg, quality, ozel_deger, status)
        elif tur == "fruit":
            return FruitHarvest(harvest_id, field_id, crop, amount_kg, quality, ozel_deger, status)
        return None

#Hasat kaydını depoya alır.
    def depola(self, kayit):
        if kayit is not None:
            self.repository.ekle(kayit)

#Kayıtlı hasatların toplam miktarını döndürür.
    def total_amount(self):
        toplam= 0
        for kayit in self.repository.listele():
            toplam += kayit.amount_kg
        return toplam

#Toplam bozulmuş hasat miktarı.
    def spoiled_total_amount(self):
        toplam = 0
        for kayit in self.repository.durum_liste("spoiled"):
            if kayit.status != "sold":
                toplam += kayit.amount_kg
        return toplam

#Bozulmus hasatları işaretler.
    def bozuk_urun(self, kayit):
        if kayit is not None:
            kayit.status = "spoiled"

#Kaliteye göre ürün listeleme.
    def kalite_listele(self, quality):
        pass

#Parsele göre verim raporu üretme
    def parsele_gore_verim(self, field_id):
        pass

#Satılmıs ürün işaretleme
    def satilmis_urun(self, kayit):
        if kayit is not None:
            kayit.status = "sold"

#Satılmış toplam ürün miktarı
    def sold_total_amount(self):
        toplam = 0
        for kayit in self.repository.durum_liste("sold"):
            toplam += kayit.amount_kg
        return toplam