from app.modules.module_2.base import IrrigationPlanBase

class IrrigationPlanRepository:
    #Sulama planlarini saklayan ve filtreleyen depo sinifi.

    def __init__(self):
        self.planlar = []
        
    def plan_ekle(self,plan):
        if not isinstance(plan,IrrigationPlanBase):
            raise TypeError("Plan ,IrrigationPlanBase turunde olmalidir.")
        self.planlar.append(plan)

    def plan_sil(self,plan_id):
        if not plan_id or not str(plan_id).strip():
            raise ValueError("Plan ID bos olamaz")

    def id_ile_bulma(self,plan_id):
        pass
    
    def parsele_göre_filtreleme(self,field_id):
        pass

    def tarihe_göre_filtrele(self,baslangic_tarihi,bitis_tarihi):
        pass
    