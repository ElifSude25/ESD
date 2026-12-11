from abc import ABC, abstractmethod
from .exceptions import StockError, DataError, StatusTransitionError
#Hasat turlerinin ortak ozellikleri
class HarvestBase(ABC):
    valid_statuses = ("recorded", "spoiled", "sold", "stored")
    valid_qualities = ("dusuk", "orta", "yuksek")
    allowed_transitions = {"recorded": {"stored", "spoiled"}, "stored": {"spoiled", "sold"}, "spoiled": set(), "sold": set()}

    def __init__(self, harvest_id, field_id, crop_name, amount_kg, quality, status="recorded"):
        self.harvest_id = harvest_id
        self.field_id = field_id
        self.crop_name = crop_name
        self.amount_kg = amount_kg
        self.quality = quality
        self._sold_kg = 0
        self.status = status
        self._history = [{"action": "created", "amount_kg": self._amount_kg, "status": self._status}]

# Hasat miktarı
    @property
    def amount_kg(self):
        return self._amount_kg

#Gecerli hasat miktari kontrolu    
    @amount_kg.setter
    def amount_kg(self, yeni):
        self._amount_kg = self.validate_positive(yeni, "amount_kg")

#Hasat durumu
    @property
    def status(self):
        return self._status

#Gecerli hasat durumu kontrolu    
    @status.setter
    def status(self, yeni):
        if yeni not in self.valid_statuses:
            raise DataError(f"Gecersiz durum: {yeni}. Gecerli durumlar: {self.get_valid_statuses()}")
        old_value =getattr(self, "_status", None)
        if old_value is not None and yeni not in self.allowed_transitions[old_value]:
            raise StatusTransitionError(f"Bu geçişe izin verilmez: {old_value},{yeni}")
        self._status = yeni
        if hasattr(self, "_history"):
            self._history.append({"action": "status_changed", "amount_kg": self.remaining_kg, "status": yeni})

#Urun kalitesi
    @property
    def quality(self):
        return self._quality

#Gecerli kalite kontrolü
    @quality.setter
    def quality(self, yeni):
        if yeni not in self.valid_qualities:
            raise DataError(f"Gecersiz kalite: {yeni}")
        self._quality = yeni

#Depoda kalan miktar
    @property
    def remaining_kg(self):
        return round(self._amount_kg - self._sold_kg, 6)

#Satilan miktar
    @property
    def sold_kg(self):
        return self._sold_kg

#Urun adi
    @property
    def crop_name(self):
        return self._crop_name

#Urun adi bos olamaz
    @crop_name.setter
    def crop_name(self, yeni):
        self._crop_name = self.validate_text(yeni, "crop_name")

#Hasat durum guncellemesi
    def update_status(self, yeni_status):
        self.status = yeni_status

#Depodan urun çikarir
    def withdraw(self, amount_kg):
        self.validate_positive(amount_kg, "amount_kg")
        if self.status != "stored":
            raise StatusTransitionError("Sadece kayitli urunlerden cikis yapilabilir")
        if amount_kg > self.remaining_kg:
            raise StockError(f"Depoda istenen kadar {amount_kg} urun yok. Kalan miktar: {self.remaining_kg}")
        self._sold_kg = round(self._sold_kg + amount_kg, 6)
        self._history.append({"action": "withdrawn", "amount_kg": amount_kg, "status": self.status})
        if self.remaining_kg == 0:
            self.status = "sold"

#Gecerli durum listesini dondurur
    @classmethod
    def get_valid_statuses(cls):
        return list(cls.valid_statuses)

#Sozlukten bu sinifin bir ornegini dondurur 
    @classmethod
    def from_dict(cls, data):
        return cls(**data)

#pzitif sayi kontrolu
    @staticmethod
    def validate_positive(value, name):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            raise DataError(f"{name} 0'dan buyuk olmali")
        return value

#Bos olmayan metin kontrolu
    @staticmethod
    def validate_text(value, name):
        if not isinstance(value,str) or not value.strip():
            raise DataError(f"{name} bos olamaz")
        return value.strip()

#Urun kalitesi degerlendirme
    @abstractmethod
    def evaluate_quality(self):
        pass

#Urun turune gore net miktar
    @abstractmethod
    def calculate_net_amount(self):
        pass

#Bozulma riskini hesaplama
    @abstractmethod
    def spoilage_risk(self):
        pass

#Ortak alanlari sozluge ceevirir
    def to_dict(self):
         return {"harvest_id": self.harvest_id, "field_id": self.field_id, "crop_name": self.crop_name,"amount_kg": self.amount_kg, "quality": self.quality, "status": self.status}

    def get_history(self):
        return [dict(item) for item in self._history]