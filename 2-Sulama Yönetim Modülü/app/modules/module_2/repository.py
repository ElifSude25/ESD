from app.modules.module_2.base import IrrigationPlanBase

class IrrigationPlanRepository:
    #Sulama planlarini saklayan ve filtreleyen depo sinifi.

    def __init__(self,depo_doluluk_yuzde=100, depo_kapasite_litre=10000):
        self.planlar = []
        self.depo_doluluk_yuzde = depo_doluluk_yuzde
        self.depo_kapasite_litre = depo_kapasite_litre
        
    def plan_ekle(self,plan):
        if not isinstance(plan,IrrigationPlanBase):
            raise TypeError("Plan ,IrrigationPlanBase turunde olmalidir.")
        self.planlar.append(plan)

    def plan_sil(self,plan_id):
        if not plan_id or not str(plan_id).strip():
            raise ValueError("Plan ID bos olamaz")
        for plan in self.planlar:
            if getattr(plan,"plan_id", getattr(plan,"id",None)) == plan_id:
                self.planlar.remove(plan)
                return True

        return False

    def id_ile_bulma(self,plan_id):
        if not plan_id or not str(plan_id).strip():
            raise ValueError("Plan ID bos olamaz")

        for plan in self.planlar:
            if getattr(plan, "plan_id",getattr(plan,"id",None)) == plan_id:
                return plan

        return None
    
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