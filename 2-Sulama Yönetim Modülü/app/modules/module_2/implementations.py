from app.modules.module_2.base import IrrigationPlanBase
from app.modules.module_2.repository import IrrigationPlanRepository

class DripIrrigation(IrrigationPlanBase):
    #Damla sulama yontemi icin alt sinif.

    def __init__(self, plan_id, water_liters, schedule_date,number_of_drippers, status="planned"):
        pass

    def su_tuketimini_hesapla(self):
        pass      

    def plan_tanimla(self):
        pass

class SprinklerIrrigation(IrrigationPlanBase):
    #yagmurlama sulama yontemi icin alt sinif.

    def __init__(self, plan_id, water_liters, schedule_date, yagmurlama_yaricapi, status="planned"):
        pass

    def su_tuketimini_hesapla(self):
        pass

    def plan_tanimla(self):
       pass

class FloodIrrigation(IrrigationPlanBase):
    #salma sulama yontemi icin alt sinif.

    def __init__(self, plan_id, water_liters, schedule_date,su_yuksekligi,status="planned"):
        pass
    
    def sulama_plani_olustur(self,plan,arsa_bos_mu=False):
        pass
    
    def islemini_calistir_tamamla(self,plan_id):
        pass
    
    def yagmurlu_gun_sulama_yapma(self, plan_id, is_rainy):
        pass
    
    def ture_gore_tuketim_hesapla(self):
        pass

    def parsele_gore_sulama_listele(self,field_id):
        pass

    def aylik_su_tuketim_raporu(self,yil,ay):
        pass
    

        