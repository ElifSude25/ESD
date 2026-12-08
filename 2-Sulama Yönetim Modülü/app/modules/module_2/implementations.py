from app.modules.module_2.base import IrrigationPlanBase

class DripIrrigation(IrrigationPlanBase):
    #Damla sulama yontemi icin alt sinif.

    def __init__(self, plan_id,field_id ,water_liters, schedule_date,number_of_drippers, status="planned"):
        super().__init__(plan_id,field_id,water_liters,schedule_date,status)
        self.number_of_drippers = number_of_drippers
    

    def su_tuketimini_hesapla(self):
        return self.water_liters + (3 * self.number_of_drippers)  

    def plan_tanimla(self):
        return f"{self.plan_id} | {self.field_id} | {self.water_liters} Litre | {self.schedule_date} | {self.status} | {self.number_of_drippers}"

class SprinklerIrrigation(IrrigationPlanBase):
    #yagmurlama sulama yontemi icin alt sinif.

    def __init__(self, plan_id,field_id,water_liters, schedule_date, yagmurlama_yaricapi, status="planned"):
        super().__init__(plan_id,field_id,water_liters,schedule_date,status)
        self.yagmurlama_yaricapi = yagmurlama_yaricapi
        
    def su_tuketimini_hesapla(self):
        return self.water_liters + (5 * self.yagmurlama_yaricapi)

    def plan_tanimla(self):
       return f"{self.plan_id} | {self.field_id} |  {self.water_liters} Litre | {self.schedule_date} | {self.status} | {self.yagmurlama_yaricapi} cm"

class FloodIrrigation(IrrigationPlanBase):
    #salma sulama yontemi icin alt sinif.

    def __init__(self, plan_id,field_id ,water_liters, schedule_date,su_yuksekligi,status="planned"):
        super().__init__(plan_id,field_id,water_liters,schedule_date,status)
        self.su_yuksekligi = su_yuksekligi
    
    def su_tuketimini_hesapla(self):
        return self.water_liters + (15 * self.su_yuksekligi)
        
    def plan_tanimla(self):
        return f"{self.plan_id} | {self.field_id} | {self.water_liters} Litre | {self.schedule_date} | {self.status} | {self.su_yuksekligi} cm"
        
    
    def yagmurlu_gun_sulama_yapma(self, plan_id, is_rainy):
        if not plan_id or not str(plan_id).strip():
            raise ValueError("Plan ID bos olamaz")
        else: 
            if is_rainy :
                self.status = "skipped"
                return "Yagmurdan dolayi sulama atlandi"
            else:
                return "Sulama devam ediyor"
            
    def sulama_araligi_hesapla(self,buharlasma_hizi):
        if not isinstance(buharlasma_hizi,int) or isinstance(buharlasma_hizi, bool) or  buharlasma_hizi <= 0 :
            raise ValueError("Tamsayi ve sifirdan büyük olmali")
        if self.su_yuksekligi <= 0 :
            raise ValueError("Sifirdan buyuk olmali")
        kac_gunde_bir = self.su_yuksekligi / buharlasma_hizi
        return kac_gunde_bir
        

    def parsele_gore_listele(self, field_id, mevcut_saat, kullanilan_saat, sira_geldi_mi=False):
        izin_baslangic_saati = 8
        izin_bitis_saati = 12
        izin_verilen_sulama_saati = 4

        if not field_id or not str(field_id).strip():
            raise ValueError("Parsel ID bos olamaz")

        if not sira_geldi_mi:
            return f"{field_id} parseli icin sulama sirasi gelmedi , kullanim engellendi"

        if not izin_baslangic_saati <= mevcut_saat <= izin_bitis_saati:
            return f"Kacak/sirasiz kullanim engellendi: {field_id} parseli icin izinli saat araligi {izin_baslangic_saati}:00 - {izin_bitis_saati}:00 arasidir."

        if kullanilan_saat > izin_verilen_sulama_saati:
            return f"Kacak/sirasiz kullanim engellendi: {field_id} parseli icin taninan su alma suresi ({izin_verilen_sulama_saati} saat) asildi."

        return f"{field_id} parseli icin sulama sirasi uygun"
    
    def aylik_su_tuketim_raporu(self,ay):
        if not isinstance(ay, int) or isinstance(ay, bool) or not 1 <= ay <= 12:
            raise ValueError("Ay 1 ile 12 arasinda bir tamsayi olmalidir.")

        tuketim = self.su_tuketimini_hesapla()
        return f"{ay}. ay aylik su tuketim raporu: {tuketim} litre"
    
    bitki_haftalik_ihtiyaclari = {
        "domates": {
            "fide": 1500,
            "ciceklenme": 2800,
            "meyve": 3500,
        },
        "misir": {
            "fide": 2000,
            "ciceklenme": 3600,
            "meyve": 4200,
        },
    }

    @staticmethod
    def _metin_normalize_et(deger):
        if not isinstance(deger, str):
            return None
        return deger.strip().lower().replace("i̇", "i").replace("ı", "i").replace("ç", "c").replace("ş", "s").replace("ğ", "g").replace("ü", "u").replace("ö", "o")

    @classmethod
    def bitki_haftalik_ihtiyac_getir(cls, bitki_turu, evre):
        bitki_key = cls._metin_normalize_et(bitki_turu)
        evre_key = cls._metin_normalize_et(evre)

        if not bitki_key or bitki_key not in cls.bitki_haftalik_ihtiyaclari:
            raise ValueError("Gecersiz bitki turu. 'Domates' veya 'Misir' seciniz.")

        evre_tablosu = cls.bitki_haftalik_ihtiyaclari[bitki_key]
        if not evre_key or evre_key not in evre_tablosu:
            raise ValueError("Gecersiz buyume evresi. 'fide', 'ciceklenme' veya 'meyve' seciniz.")

        haftalik_litre = evre_tablosu[evre_key]
        return f"{bitki_turu.strip()} ({evre.strip()}) haftalik su ihtiyaci: {haftalik_litre} Litre"
        