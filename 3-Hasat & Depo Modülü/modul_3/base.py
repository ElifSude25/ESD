from abc import ABC, abstractmethod
#Hasat turlerinin ortak ozellikleri
class HarvestBase(ABC):
    gecerli_statu = ("recorded", "spoiled", "sold", "stored")

    def __init__(self, harvest_id, field_id, crop_name, amount_kg, quality, status="recorded"):
        self.harvest_id = harvest_id
        self.field_id = field_id
        self.crop_name = crop_name
        self.amount_kg = amount_kg
        self.quality = quality
        self.status = status

# Hasat miktarı
    @property
    def amount_kg(self):
        return self._amount_kg

#Gecerli hasat miktari kontrolu    
    @amount_kg.setter
    def amount_kg(self, yeni):
        if not isinstance(yeni, int) or yeni is None or yeni<=0:
            raise ValueError("0'dan buyuk bir sayi olmali")
        self._amount_kg = yeni

#Hasat durumu
    @property
    def status(self):
        return self._status

#Gecerli hasat durumu kontrolu    
    @status.setter
    def status(self, yeni):
        if yeni not in self.gecerli_statu:
            raise ValueError(f"Gecersiz durum: {yeni}")
        self._status = yeni

#Hasat durum guncellemesi
    def update_status(self, yeni_status):
        self.status = yeni_status

#Urun kalitesi degerlendirme
    @abstractmethod
    def kalite_degerlendirme(self):
        pass

#Urun turune gore net miktar
    @abstractmethod
    def net_miktar(self):
        pass