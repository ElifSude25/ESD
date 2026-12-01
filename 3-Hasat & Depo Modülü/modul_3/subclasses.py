from base import HarvestBase
#Tahil hasat kaydi
class GrainHarvest(HarvestBase):
    def __init__(self, harvest_id, field_id, crop_name, amount_kg, quality, status="recorded"):
        super().__init__(harvest_id, field_id, crop_name, amount_kg, quality, status)
        self.nem_orani = self.nem_orani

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

class VegetableHarvest(HarvestBase):
    pass

class FruitHarvest(HarvestBase):
    pass