from base import HarvestBase
#Tahil hasat kaydi
class GrainHarvest(HarvestBase):
    def __init__(self, harvest_id, field_id, crop_name, amount_kg, quality, nem_orani, status="recorded"):
        super().__init__(harvest_id, field_id, crop_name, amount_kg, quality, status)
        self.nem_orani = nem_orani

#Nem oraina gore kalite degerlendirmesi
    def kalite_degerlendirme(self):
        if self.nem_orani < 14:
            return "iyi"
        elif self.nem_orani <18:
            return "orta"
        return "dusuk"

#Nem oranina gore kullanilabilir net miktar
def net_miktar(self):
    pass

#Sebze hasat kaydı
class VegetableHarvest(HarvestBase):
    def __init__(self, harvest_id, field_id, crop_name, amount_kg, quality, raf_omru, status="recorded"):
        super().__init__(harvest_id, field_id, crop_name, amount_kg, quality, status)
        self.raf_omru = raf_omru

    def kalite_degerlendirme(self):
        return super().kalite_degerlendirme()

    def net_miktar(self):
        pass

class FruitHarvest(HarvestBase):
    def __init__(self, harvest_id, field_id, crop_name, amount_kg, quality,kalibre, status="recorded"):
        super().__init__(harvest_id, field_id, crop_name, amount_kg, quality, status)
        self.kalibre = kalibre

    def kalite_degerlendirme(self):
            return super().kalite_degerlendirme()
    
    def net_miktar(self):
            pass