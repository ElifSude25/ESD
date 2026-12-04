from abc import ABC , abstractmethod
from datetime import date
from typing import Any

class IrrigationPlanBase(ABC):
    # Sulama planlari icin ortak temel soyut sinif .
    def __init__(self,plan_id,water_liters,schedule_date,status="planned"):
        self.plan_id = plan_id
        self.water_liters = water_liters
        self.schedule_date =schedule_date
        self.status = status

    @property
    def water_liters(self):
        return self._water_liters
    @water_liters.setter
    def water_liters(self,yeni):
        if not isinstance(yeni,int) or not yeni > 0 :
            raise ValueError("Yeni deger pozitif tamsayi olmali.")
        self._water_liters = yeni
    @property
    def status(self):
        return self._status
    
    @status.setter
    def status(self):
        pass
    @abstractmethod
    def su_tuketimini_hesapla(self):
        pass
    @abstractmethod
    def plan_tanimla(self):
        pass

    def baslama_plani(self):
        pass
    def bitirme_plani(self):
        pass

    @classmethod
    def sozlukten_gelen(cls,sozluk):
        pass
    @classmethod
    def yedekplan(cls,plan_id,field_id):
        pass
    @staticmethod
    def gecerlilik_durumu(status):
        pass
    @staticmethod
    def litreden_metrekupe(liters):
        if liters < 0 :
            raise ValueError("Litre degeri negatif olamaz")
        return liters / 1000
    


