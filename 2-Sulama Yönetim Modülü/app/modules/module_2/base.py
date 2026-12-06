from abc import ABC , abstractmethod
from datetime import date
from typing import Any

class IrrigationPlanBase(ABC):
    # Sulama planlari icin ortak temel soyut sinif .
    def __init__(self,plan_id,field_id,water_liters,schedule_date,status="planned"):
        self.plan_id = plan_id
        self.field_id = field_id
        self.water_liters = water_liters
        self.schedule_date =schedule_date
        self.status = status

    @property
    def water_liters(self):
        return self._water_liters
    @water_liters.setter
    def water_liters(self,yeni):
        if isinstance(yeni,bool) or  not isinstance(yeni,int) or not yeni > 0 :
            raise ValueError("Yeni deger pozitif tamsayi olmali.")
        self._water_liters = yeni
    @property
    def status(self):
        return self._status
    
    @status.setter
    def status(self,yeni_durum):
        gecerli_durumlar = ["planned","running","completed","skipped"]
        if yeni_durum not in gecerli_durumlar:
            raise ValueError("Gecerli durum değil")
        self._status = yeni_durum
    
    @abstractmethod
    def su_tuketimini_hesapla(self):
        pass
    @abstractmethod
    def plan_tanimla(self):
        pass

    def baslama_plani(self):
        if self.status == "planned":
            self.status = "running"
        else:
            raise ValueError("Yanlis durum")
        
    def bitirme_plani(self):
        if self.status == "running":
            self.status = "completed"
        else:
            raise ValueError("Henüz başlamiş plan doğrudan tamamlanamasin")

    @classmethod
    def sozlukten_gelen(cls,sozluk):
        if not isinstance(sozluk,dict):
            raise TypeError("Sozluk parametresi dict olmali")
        
        anahtarlar = ("plan_id","field_id","water_liters","schedule_date")
        for anahtar in anahtarlar:
            if anahtar not in sozluk:
                raise KeyError(f"Eksik anahtar:{anahtar}")
        return cls(
            sozluk["plan_id"],
            sozluk["field_id"],
            sozluk["water_liters"],
            sozluk["schedule_date"],
            sozluk.get("status","planned"),
        )
    
    @classmethod
    def yedekplan(cls,plan_id,field_id):
        return cls(plan_id,field_id,1000,date.today(),"planned")
      
    @staticmethod
    def gecerlilik_durumu(status):
        gecerli = ("planned","running","completed","skipped")
        return status in gecerli
        
    @staticmethod
    def litreden_metrekupe(liters):
        if liters < 0 :
            raise ValueError("Litre degeri negatif olamaz")
        return liters / 1000
    


