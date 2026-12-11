from app.modules.module_2.base import IrrigationPlanBase
# Sulama planlarini listede tutan, filtreleyen, depo seviyesini izleyen ve rapor ureten sinif
class IrrigationPlanRepository:
    # Plan listesini ve varsayilan depo kapasite/doluluk degerlerini baslatir
    def __init__(self,depo_doluluk_yuzde=100, depo_kapasite_litre=10000):
        self.planlar = []
        self.depo_doluluk_yuzde = depo_doluluk_yuzde
        self.depo_kapasite_litre = depo_kapasite_litre
    # Yalnizca IrrigationPlanBase turevi nesnelerin depoya eklenmesine izin verir    
    def plan_ekle(self,plan):
        if not isinstance(plan,IrrigationPlanBase):
            raise TypeError("Plan ,IrrigationPlanBase turunde olmalidir.")
        self.planlar.append(plan)
# Verilen plan_id ile eslesen plani listeden kaldirir; silme basariliysa True dondurur
    def plan_sil(self,plan_id):
        if not plan_id or not str(plan_id).strip():
            raise ValueError("Plan ID bos olamaz")
        for plan in self.planlar:
            if getattr(plan,"plan_id", getattr(plan,"id",None)) == plan_id:
                self.planlar.remove(plan)
                return True

        return False
    # plan_id (veya alternatif id alanlari) uzerinden ilgili plan nesnesini bulur
    def id_ile_bulma(self,plan_id):
        if not plan_id or not str(plan_id).strip():
            raise ValueError("Plan ID bos olamaz")

        for plan in self.planlar:
            if getattr(plan, "plan_id",getattr(plan,"id",None)) == plan_id:
                return plan

        return None
    # Belirtilen parsel kimligine ait tum planlari liste olarak dondurur
    def parsele_gore_filtreleme(self, field_id):
        if not field_id or not str(field_id).strip():
            raise ValueError("Parsel ID bos olamaz")

        sonuclar = []
        for plan in self.planlar:
            parsel_degeri = getattr(
                plan, "field_id", getattr(plan, "parsel_id", getattr(plan, "parsel", None))
            )
            if parsel_degeri == field_id:
                sonuclar.append(plan)

        return sonuclar

    # Baslangic ve bitis tarihleri arasindaki (sinirlar dahil) planlari filtreler
    def tarihe_gore_filtrele(self, baslangic_tarihi, bitis_tarihi):
        if not baslangic_tarihi or not bitis_tarihi:
            raise ValueError("Baslangic ve bitis tarihi bos olamaz")
        if baslangic_tarihi > bitis_tarihi:
            raise ValueError("Baslangic tarihi bitis tarihinden buyuk olamaz")

        sonuclar = []
        for plan in self.planlar:
            plan_tarihi = getattr(plan, "schedule_date", None)
            if plan_tarihi is not None and baslangic_tarihi <= plan_tarihi <= bitis_tarihi:
                sonuclar.append(plan)

        return sonuclar

    def depo_seviyesi_guncelle(self, yeni_yuzde):
        if not isinstance(yeni_yuzde, int) or isinstance(yeni_yuzde, bool) or not 0<= yeni_yuzde <= 100 :
            raise ValueError("Verilen aralikta bir tamsayi olmali")

        self.depo_doluluk_yuzde = yeni_yuzde

        if self.depo_doluluk_yuzde < 15 :
            return "UYARI: Depo seviyesi %15'in altinda! Pompa guvenlik icin durduruldu."

        return f"Depo seviyesi guncellendi: %{self.depo_doluluk_yuzde}"
    
    def pompa_calisabilir_mi(self):
        return self.depo_doluluk_yuzde >= 15

    def tasarruf_raporu(self):
        atlanan_plan_sayisi = 0
        tasarruf_edilen_litre = 0 

        for plan in self.planlar :
            if plan.status == "skipped" :
                atlanan_plan_sayisi += 1
                tasarruf_edilen_litre += plan.water_liters

        tasarruf_m3 = tasarruf_edilen_litre / 1000 
        return f"Atlanan plan sayisi: {atlanan_plan_sayisi} | Tasarruf edilen su: {tasarruf_edilen_litre} Litre ({tasarruf_m3} m3/ton)"
    # Verilen durum ('planned', 'running', 'completed', 'skipped') bilgisine gore planlari suzer
    def duruma_gore_filtrele(self,durum):
        gecerli_durumlar = ["planned", "running", "completed", "skipped"]
        if durum not in gecerli_durumlar :
            raise ValueError("Gecerli durum değil")

        sonuclar = []
        for plan in self.planlar :
            if getattr(plan, "status", None) == durum :
                sonuclar.append(plan)

        return sonuclar

    def parsele_gore_toplam_tuketim(self, field_id):
        if not field_id or not str(field_id).strip() :
            raise ValueError("Parsel ID bos olamaz")

        toplam = 0
        for plan in self.planlar:
            if getattr(plan, "field_id", None) == field_id :
                toplam += plan.su_tuketimini_hesapla()

        return toplam 

    def kalan_depo_kapasitesi_litre(self):
        mevcut_su_litre = self.depo_kapasite_litre * (self.depo_doluluk_yuzde / 100)
        return int(mevcut_su_litre)
    
    def plan_baslatmayi_kontrol_et(self, plan_id):
        if not plan_id or not str(plan_id).strip() :
            raise ValueError("Plan ID bos olamaz")

        if not self.pompa_calisabilir_mi() :
            return "Pompa calistirilamaz: depo doluluk seviyesi %15'in altinda."
        
        plan = self.id_ile_bulma(plan_id)
        if plan is None :
            return f"{plan_id} ID'li plan bulunamadi."
        
        plan.baslama_plani()
        return f"{plan_id} ID'li plan baslatildi."
    # Henuz bitmemis veya atlanmamis ('planned' ve 'running') aktif planlari getirir
    def aktif_veya_planli_planlar(self):
        sonuc = []
        for plan in self.planlar :
            if plan.status in ("planned", "running"):
                sonuc.append(plan)

        return sonuc

    def toplam_tuketim(self):
        toplam = 0
        for plan in self.planlar :
            toplam += plan.su_tuketimini_hesapla()

        return round(toplam, 2)

    def durum_ozeti_sayilari(self):
        sayilar = {
            "planned": 0,
            "running": 0,
            "completed": 0,
            "skipped": 0,
        }
        for plan in self.planlar:
            if plan.status in sayilar :
                sayilar[plan.status] += 1

        return sayilar

    def en_yuksek_tuketimli_plan(self):
        if not self.planlar:
            return None

        en_yuksek = self.planlar[0]
        for plan in self.planlar[1:] :
            if plan.su_tuketimini_hesapla() > en_yuksek.su_tuketimini_hesapla() :
                en_yuksek = plan

        return en_yuksek

    def plani_duruma_gore_guncelle(self, plan_id, yeni_durum) :
        plan = self.id_ile_bulma(plan_id)
        if plan is None:
            return f"{plan_id} bulunamadi."

        if not plan.durum_gecis_gecerli_mi(yeni_durum) :
            return f"{plan.status} -> {yeni_durum} gecisi gecersiz."
        plan.status = yeni_durum
        return f"{plan_id} durumu '{yeni_durum}' olarak guncellendi."

    def turu_ne_olan_planlar(self, sinif_turu):
        if not isinstance(sinif_turu, type) or not issubclass(sinif_turu, IrrigationPlanBase):
            raise TypeError("sinif_turu bir IrrigationPlanBase sinifi olmalidir.")

        return [plan for plan in self.planlar if isinstance(plan, sinif_turu)]

    def toplam_maliyet_tahmini(self, litre_birim_fiyati):
        if isinstance(litre_birim_fiyati, bool) or not isinstance(litre_birim_fiyati, (int, float)) or litre_birim_fiyati < 0:
            raise ValueError("litre_birim_fiyati negatif olmayan bir sayi olmalidir.")

        toplam_litre = sum(plan.su_tuketimini_hesapla() for plan in self.planlar)
        return round(toplam_litre * litre_birim_fiyati, 2)

    def gecikmis_planlar(self, referans_tarih):
        return [plan for plan in self.planlar if plan.gecikmeli_mi(referans_tarih)]
    
    def duruma_gore_planlar(self, durum):
        if not isinstance(durum, str) or not durum.strip():
            raise ValueError("durum bos olmayan metin olmali.")
        hedef = durum.strip()
        return [plan for plan in self.planlar if plan.status == hedef]

    def ortalama_tuketim_litre(self):
        if not self.planlar:
            return 0.0
        toplam = sum(plan.su_tuketimini_hesapla() for plan in self.planlar)
        return round(toplam / len(self.planlar), 2)

    def ozet_raporu_listesi(self):
        return [plan.ozet_satiri() for plan in self.planlar]

    def plani_kaldir(self, plan_id):
        if not isinstance(plan_id, str) or not plan_id.strip():
            raise ValueError("plan_id bos olmayan metin olmali.")
        hedef_id = plan_id.strip()
        for indeks, plan in enumerate(self.planlar):
            if plan.plan_id == hedef_id:
                del self.planlar[indeks]
                return True
        return False

    def tarihteki_planlar(self, hedef_tarih):
        from datetime import date
        if not isinstance(hedef_tarih, date):
            raise ValueError("hedef_tarih bir date nesnesi olmali.")
        return [plan for plan in self.planlar if plan.schedule_date == hedef_tarih]

    def duruma_gore_toplam_litre(self, durum):
        planlar = self.duruma_gore_planlar(durum)
        return sum(plan.su_tuketimini_hesapla() for plan in planlar)
    
    def genel_istatistik_ozeti(self, referans_tarih):
        toplam_plan = len(self.planlar)
        toplam_su = sum(p.su_tuketimini_hesapla() for p in self.planlar)
        gecikmis_sayisi = len(self.gecikmis_planlar(referans_tarih))
        en_yuksek = self.en_yuksek_tuketimli_plan()
        return {
            "toplam_plan": toplam_plan,
            "toplam_litre": round(toplam_su, 2),
            "ortalama_litre": self.ortalama_tuketim_litre(),
            "gecikmis_plan_sayisi": gecikmis_sayisi,
            "en_yuksek_plan_id": en_yuksek.plan_id if en_yuksek else None,
        }
        


    


        


    

