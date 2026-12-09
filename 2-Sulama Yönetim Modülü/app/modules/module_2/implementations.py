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

    def damla_debisi_saatlik(self, sulama_suresi_saat):
            if not isinstance(sulama_suresi_saat, int) or isinstance(sulama_suresi_saat, bool) or sulama_suresi_saat <= 0 :
                raise ValueError("Tamsayi ve pozitif olmali")
    
            toplam_litre = self.su_tuketimini_hesapla()
            debi = toplam_litre / sulama_suresi_saat
            return round(debi,2)

    def uygun_damla_araligi_cm(self, bitki_turu):
        if not isinstance(bitki_turu, str) or not bitki_turu.strip() :
            raise ValueError("Bitki türü bos olamaz")

        bitki = bitki_turu.strip().lower() 
        araliklar = {
            "domates": 30,
            "biber": 30,
            "salatalik": 30,
            "misir": 40 ,
            "pamuk": 40
        }
        return araliklar.get(bitki, 25)

    def gunluk_damla_ihtiyaci(self, sulama_gun_sayisi) :
        if not isinstance(sulama_gun_sayisi, int) or isinstance(sulama_gun_sayisi, bool) or sulama_gun_sayisi <= 0 :
            raise ValueError("Tamsayi ve pozitif olmali")
        
        toplam_litre = self.su_tuketimini_hesapla()
        return round(toplam_litre / sulama_gun_sayisi, 2)

    def hat_sayisi_tahmini(self, sira_uzunlugu_metre, damlatma_araligi_metre) :
        if not isinstance(sira_uzunlugu_metre,(int,float)) or isinstance(sira_uzunlugu_metre, bool) or  sira_uzunlugu_metre <= 0 :
            raise ValueError("Sifirdan buyuk int veya float olmali")

        if not isinstance(damlatma_araligi_metre,(int,float)) or isinstance(damlatma_araligi_metre, bool) or  damlatma_araligi_metre <= 0 :
            raise ValueError("Sifirdan buyuk int veya float olmali")

        damlatma_noktasi = sira_uzunlugu_metre / damlatma_araligi_metre
        return max(1, round(damlatma_noktasi / 50))

    def damlatma_debisi_saatlik(self, sulama_suresi_saat):
        if isinstance(sulama_suresi_saat, bool) or not isinstance(sulama_suresi_saat, (int, float)) or sulama_suresi_saat <= 0:
            raise ValueError("sulama_suresi_saat sifirdan buyuk sayi olmali.")
        return round(self.su_tuketimini_hesapla() / sulama_suresi_saat, 2)

    def gubre_enjeksiyon_ml(self, konsantrasyon_ml_per_100l):
        if (
            isinstance(konsantrasyon_ml_per_100l, bool)
            or not isinstance(konsantrasyon_ml_per_100l, (int, float))
            or konsantrasyon_ml_per_100l < 0
        ):
            raise ValueError("konsantrasyon_ml_per_100l negatif olmayan sayi olmali.")
        litre = self.su_tuketimini_hesapla()
        return round((litre / 100.0) * konsantrasyon_ml_per_100l, 2)

class SprinklerIrrigation(IrrigationPlanBase):
    #yagmurlama sulama yontemi icin alt sinif.

    def __init__(self, plan_id,field_id,water_liters, schedule_date, yagmurlama_yaricapi, status="planned"):
        super().__init__(plan_id,field_id,water_liters,schedule_date,status)
        self.yagmurlama_yaricapi = yagmurlama_yaricapi
        
    def su_tuketimini_hesapla(self):
        return self.water_liters + (5 * self.yagmurlama_yaricapi)

    def plan_tanimla(self):
       return f"{self.plan_id} | {self.field_id} |  {self.water_liters} Litre | {self.schedule_date} | {self.status} | {self.yagmurlama_yaricapi} cm"

    def ruzgar_kaybi_uyarisi(self, ruzgar_hizi_kmh):
        if not isinstance(ruzgar_hizi_kmh, int) or isinstance(ruzgar_hizi_kmh, bool) or ruzgar_hizi_kmh < 0 :
            raise ValueError("Tamsayi ve pozitif olmali")
        
        if ruzgar_hizi_kmh > 25 :
            return "Yuksek ruzgar uyarisi: su savrulmasi ve buharlasma kaybi fazla olabilir."
        
        elif ruzgar_hizi_kmh >= 10 :
            return "Orta ruzgar seviyesi: yagmurlama dagilimini kontrol edin."

        else:
            return "Ruzgar seviyesi uygun: yagmurlama icin elverisli kosul."
        
    def basinc_durumu(self, basinc_bar):
        if not isinstance(basinc_bar, int) or isinstance(basinc_bar, bool) or basinc_bar <=0 :
            raise ValueError("Basinc bar değeri pozitif tamsayi olmali")

        if basinc_bar < 2 :
            return "Dusuk basinc: yagmurlama basliklari tam acilmayabilir."
        elif basinc_bar <= 4 :
            return "Ideal basinc: yagmurlama sistemi dengeli calisiyor."
        else:
            return "Yuksek basinc: hat ve baslik hasarina dikkat edin."  

    def kaplama_alani_hektar(self, baslik_sayisi, etki_yaricapi_metre):
        if not isinstance(baslik_sayisi, int) or isinstance(baslik_sayisi, bool) or baslik_sayisi <= 0 :
            raise ValueError("Pozitif tam sayi olmali")
        
        if not isinstance(etki_yaricapi_metre, int) or isinstance(etki_yaricapi_metre, bool) or etki_yaricapi_metre <= 0 :
            raise ValueError("Pozitif tam sayi olmali")

        PI = 3.14
        alan_m2 = baslik_sayisi * PI * (etki_yaricapi_metre ** 2)
        return round(alan_m2 / 10000, 4)

    def buharlasma_kaybi_tahmini(self, sicaklik_derece) :
        if not isinstance(sicaklik_derece, (int,float)) or isinstance(sicaklik_derece, bool) or not  -10 <= sicaklik_derece <= 55 :
            raise ValueError("Verilen aralikta olmali")

        fazla_sicaklik = max(0, sicaklik_derece - 20)
        kayip_orani = fazla_sicaklik * 0.012
        baz_tuketim = self.su_tuketimini_hesapla()
        return round(baz_tuketim * kayip_orani, 2)

    def ruzgar_kaybi_tahmini(self, ruzgar_hizi_kmh):
        if isinstance(ruzgar_hizi_kmh, bool) or not isinstance(ruzgar_hizi_kmh, (int, float)) or ruzgar_hizi_kmh < 0:
            raise ValueError("ruzgar_hizi_kmh negatif olmayan sayi olmali.")
        if ruzgar_hizi_kmh <= 10:
            return 0.0
        oran = min(0.35, (ruzgar_hizi_kmh - 10) * 0.015)
        return round(self.su_tuketimini_hesapla() * oran, 2) 

    def atis_yaricapi_metre(self, basinc_bar):
        if isinstance(basinc_bar, bool) or not isinstance(basinc_bar, (int, float)) or basinc_bar <= 0:
            raise ValueError("basinc_bar sifirdan buyuk sayi olmali.")
        return round(4.5 + (basinc_bar * 2.1), 2)
 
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

    def tahmini_toprak_emilim_suresi_saat(self, emilim_hizi_litre_saat):
        if not isinstance(emilim_hizi_litre_saat,int) or isinstance(emilim_hizi_litre_saat, bool) or  emilim_hizi_litre_saat <= 0 :
            raise ValueError("Emilim hizi tamsayi ve sifirdan büyük olmali")
        
        toplam_litre = self.su_tuketimini_hesapla()
        sure = toplam_litre / emilim_hizi_litre_saat
        return round(sure,2)

    def tahmini_sulama_suresi_dakika(self, debi_litre_dakika):
        if not isinstance(debi_litre_dakika,int) or isinstance(debi_litre_dakika, bool) or  debi_litre_dakika <= 0 :
            raise ValueError("tamsayi ve sifirdan büyük olmali")

        toplam_litre = self.su_tuketimini_hesapla()
        sure_dakika = toplam_litre / debi_litre_dakika
        return round(sure_dakika,2)
    
    def egim_ve_kayip_ayarli_tuketim(self, egim_yuzdesi) :
        if not isinstance(egim_yuzdesi, (int, float)) or isinstance(egim_yuzdesi, bool) or not 0 <= egim_yuzdesi <= 50 :
            raise ValueError("Verilen aralikta ve int,float olmali")

        baz_tuketim = self.su_tuketimini_hesapla()
        ek_oran = egim_yuzdesi * 0.0115
        return round(baz_tuketim * (1 + ek_oran), 2)

    def tava_bolgesi_ihtiyaci(self, tava_sayisi):
        if not isinstance(tava_sayisi, int) or isinstance(tava_sayisi, bool) or  tava_sayisi <= 0 :
            raise ValueError("Sifirdan büyük tam sayi olmali")

        toplam_litre = self.su_tuketimini_hesapla()
        return round(toplam_litre / tava_sayisi, 2)

    def sizma_kaybi_litresi(self, toprak_gecirgenlik_orani=0.08):
        if isinstance(toprak_gecirgenlik_orani, bool) or not isinstance(toprak_gecirgenlik_orani, (int, float)):
            raise ValueError("toprak_gecirgenlik_orani sayi olmali.")
        if not (0.0 <= toprak_gecirgenlik_orani <= 0.6):
            raise ValueError("toprak_gecirgenlik_orani 0.0 ile 0.6 arasinda olmali.")
        return round(self.su_tuketimini_hesapla() * toprak_gecirgenlik_orani, 2)
    
    def tahmini_emilim_dakika(self, debi_litre_dakika):
        if (
            isinstance(debi_litre_dakika, bool)
            or not isinstance(debi_litre_dakika, (int, float))
            or debi_litre_dakika <= 0
        ):
            raise ValueError("debi_litre_dakika sifirdan buyuk sayi olmali.")
        return round(self.su_tuketimini_hesapla() / debi_litre_dakika, 2)

    


    