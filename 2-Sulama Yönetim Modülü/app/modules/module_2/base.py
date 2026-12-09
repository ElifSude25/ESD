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

    def sayac_tuketimini_hesapla(self,dakika,debi_litre_dakika):
        if not isinstance(dakika,int) or  isinstance(dakika,bool) or not dakika > 0 :
            raise ValueError("Pozitif ve tamsayi olmali")
        
        if not isinstance(debi_litre_dakika,int) or isinstance(debi_litre_dakika,bool) or not debi_litre_dakika > 0 :
                    raise ValueError("Pozitif ve tamsayi olmali")

        toplam_litre = dakika * debi_litre_dakika
        return f"{toplam_litre} Litre , {self.litreden_metrekupe(toplam_litre)} metreküp/ton"

    def buharlasma_onerisi_hesapla(self,sicaklik_c,nem_yuzde):
        if not isinstance(sicaklik_c,int) or  isinstance(sicaklik_c,bool)  :
            raise ValueError("Sicaklik degeri tamsayi olmali") 

        if not -20 <= sicaklik_c <= 60:
            raise ValueError("Sicaklik degeri -20 ile 60 arasinda olmalidir")

        if not isinstance(nem_yuzde,int) or  isinstance(nem_yuzde,bool) or not 0<= nem_yuzde <= 100 :
            raise ValueError("Nem yuzdesi verilen aralikta  ve tamsayi olmali")

        if sicaklik_c >= 30 and nem_yuzde <= 40:
            oran = 0.20
        elif sicaklik_c >= 25 or nem_yuzde < 50:
            oran = 0.15
        else:
            oran = 0.0

        ek_su = self.water_liters * oran
        return f"Buharlasma artisi: %{int(oran * 100)} | Onerilen ek su: {ek_su} Litre"

    def tahmini_su_maliyeti(self, litre_basi_ucret):
        if not isinstance(litre_basi_ucret,int) or  isinstance(litre_basi_ucret,bool) or  litre_basi_ucret < 0 :
            raise ValueError("Pozitif ve tamsayi olmali")

        toplam_litre = self.su_tuketimini_hesapla()
        maliyet = toplam_litre * litre_basi_ucret
        return round(maliyet,2)

    def plan_ozeti(self):
        return f"Plan: {self.plan_id} | Parsel: {self.field_id} | Durum: {self.status} | Tuketim: {self.su_tuketimini_hesapla()} L"

    def durum_gecis_gecerli_mi(self, yeni_durum):
        if not isinstance(yeni_durum, str) :
            return False

        gecis_kurallari = {
            "planned":{"running", "skipped"} ,
            "running": {"completed"} ,
            "completed": set() ,
            "skipped": set()
        }
        return yeni_durum in gecis_kurallari.get(self.status, set())

    def plan_bilgi_sozlugu(self):
        tuketim = {
            "plan_id": self.plan_id ,
            "field_id": self.field_id ,
            "status": self.status ,
            "schedule_date": self.schedule_date ,
            "su_tuketimi_litre": self.su_tuketimini_hesapla() ,
            "su_tuketimi_m3": IrrigationPlanBase.litreden_metrekupe(self.su_tuketimini_hesapla())
        }
        return tuketim
    
    def gecikmeli_mi(self, referans_tarih) :
        if not isinstance(referans_tarih, date):
            raise ValueError("referans_tarih bir date nesnesi olmali")

        if self.status in {"completed", "skipped"}: 
            return False

        return self.schedule_date < referans_tarih
    
    def plan_karsilastir_metni(self, diger_plan) :
        if not isinstance(diger_plan, IrrigationPlanBase):
            raise TypeError("diger_plan bir IrrigationPlanBase nesnesi olmali")

        benim_tuketim = self.su_tuketimini_hesapla()
        diger_tuketim = diger_plan.su_tuketimini_hesapla()
        fark = abs(benim_tuketim - diger_tuketim)

        if benim_tuketim > diger_tuketim :
            return f"{self.plan_id}, {diger_plan.plan_id} planindan {fark} L daha fazla tuketim yapiyor."
        
        elif diger_tuketim > benim_tuketim :
            return f"{diger_plan.plan_id}, {self.plan_id} planindan {fark} L daha fazla tuketim yapiyor."

        else :
            return f"{self.plan_id} ve {diger_plan.plan_id} planlari esit tuketime ({benim_tuketim} L) sahip."
        
    def ozet_satiri(self):
        return (
            f"[{self.plan_id}] tur={type(self).__name__} | "
            f"durum={self.status} | tarih={self.schedule_date} | "
            f"tuketim={self.su_tuketimini_hesapla()}L"
        )

    def kalan_gun_sayisi(self, referans_tarih):
        if not isinstance(referans_tarih, date):
            raise ValueError("referans_tarih bir date nesnesi olmali.")
        return (self.schedule_date - referans_tarih).days 

    def plan_tarihini_ertele(self, ek_gun):
        if isinstance(ek_gun, bool) or not isinstance(ek_gun, int) or ek_gun <= 0:
            raise ValueError("ek_gun pozitif tam sayi olmalidir.")
        if self.status in {"completed", "skipped"}:
            return False
        from datetime import timedelta
        self.schedule_date = self.schedule_date + timedelta(days=ek_gun)
        return True

    def sulama_saati_uygun_mu(self, saat):
        if isinstance(saat, bool) or not isinstance(saat, int) or not (0 <= saat <= 23):
            raise ValueError("saat 0 ile 23 arasinda tam sayi olmali.")
        return 5 <= saat <= 10 or 18 <= saat <= 22 




        

