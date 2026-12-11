from base import HarvestBase
from exceptions import DataError
#Tahil hasat kaydi
class GrainHarvest(HarvestBase):
    safe_moisture = 14
    max_moisture_limit = 25

    def __init__(self, harvest_id, field_id, crop_name, amount_kg, quality, moisture_percent, status="recorded"):
        super().__init__(harvest_id, field_id, crop_name, amount_kg, quality, status)
        self.moisture_percent = moisture_percent

#nem orani
    @property
    def moisture_percent(self):
         return self._moisture_percent

#Nem orani kontrolleri 0-100 arasinda olmali
    @moisture_percent.setter
    def moisture_percent(self, yeni):
         if not isinstance(yeni, (int,float)) or not 0 <= yeni <=100:
              raise DataError("Nem orani 0 ve 100 arasinda bir sayi olmali")
         self._moisture_percent = yeni

#degerler degisebilir tam karar vermedim
#Nem oraina gore kalite degerlendirmesi
    def evaluate_quality(self):
        if self.moisture_percent < self.safe_moisture:
            return "yuksek"
        elif self.moisture_percent < 18:
            return "orta"
        return "dusuk"

#Nem oranina gore kullanilabilir net miktar
    def net_amount(self):
        excess = max(0, self.moisture_percent - self.safe_moisture)
        return self.amount_kg * (100 - excess)/100

#Neme bağlı bozulma riskini hesaplar.
    def spoilage_risk(self):
        return min(1 , self.moisture_percent / self.max_moisture_limit)

#Ortak alanlara nem oranini ekler
    def to_dict(self):
         data = super().to_dict()
         data["moisture_percent"] = self.moisture_percent
         return data

#Sebze hasat kaydı
class VegetableHarvest(HarvestBase):
    def __init__(self, harvest_id, field_id, crop_name, amount_kg, quality, shelf_life, status="recorded"):
        super().__init__(harvest_id, field_id, crop_name, amount_kg, quality, status)
        self.shelf_life = shelf_life

    @property
    def shelf_life(self):
         return self._shelf_life

#Raf omru pozitif olmali
    @shelf_life.setter
    def shelf_life(self, yeni):
         self.shelf_life = self.validate_positive(yeni, "shelf_life")

#Raf omrune gore kalte degerlendirmesi
    def evaluate_quality(self):
        if self.shelf_life >10:
             return "yuksek"
        elif self.shelf_life > 5:
             return "orta"
        return "dusuk"

#Raf omrune gore net miktar hesabı
    def net_amount(self):
        kayip = 0.02
        if self.shelf_life <= 5:
             kayip = 0.10
        return self.amount_kg - (self.amount_kg * kayip)

#Bozulma riski
    def spoilage_risk(self):
         return min(1.0, 10/self.shelf_life)

#Ortak alanlara raf omrunu ekler
    def to_dict(self):
         data = super().to_dict()
         data["shelf_life"] = self.shelf_life
         return data

#Meyve hasat kaydi
class FruitHarvest(HarvestBase):
    def __init__(self, harvest_id, field_id, crop_name, amount_kg, quality,caliber, status="recorded"):
        super().__init__(harvest_id, field_id, crop_name, amount_kg, quality, status)
        self.caliber = caliber

    @property
    def caliber(self):
         return self._caliber

#kalibre pozitif olmali
    @caliber.setter
    def caliber(self, yeni):
         self._caliber = self.validate_positive(yeni, "caliber")#

#degerler degisebilir belki
#Kalibreye gore kalite degerlendirmesi 
    def evaluate_quality(self):
            if self.caliber>=70:
                 return "yuksek"
            elif self.caliber>= 55:
                 return "orta"
            return "dusuk"

#Kucuk kalibrede daha yuksek dusulmus net miktar
    def net_amount(self):
            kayip = 0.05
            if self.caliber < 55:
                 kayip = 0.15
            return self.amount_kg - (self.amount_kg * kayip)

#genisletilebilir/degistirilebilir
#Risk hesabı
    def spoilage_risk(self):
        risk = 0.2
        if self.quality == "dusuk":
             risk += 0.4
        if self.caliber < 55:
             risk += 0.2
        return risk
    
#Ortak alanlara kalibre ekler
    def to_dict(self):
         data = super().to_dict()
         data["caliber"] = self.caliber
         return data