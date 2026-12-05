#Hasat kayıtlarını bellekte saklayan ve fitreleyen depo sınıfı.
class HarvestRepository:
    def __init__(self):
        self.kayitlar= []

#Yeni bir hasat kaydını listeye ekler.
    def ekle(self, kayit):
        self.kayitlar.append(kayit)

#tüm hasat kayıtlarını listeler
    def listele(self):
        return list(self.kayitlar)

#İstenen durumdaki hasat kayıtlarını döndürür.
    def durum_liste(self, status):
        sonuc = []
        for kayit in self.kayitlar:
            if kayit.status == status:
                sonuc.append(kayit)
        return sonuc

#Belirtilen tarlaya ait hasat kayıtlarını dödürür.
    def field_id_liste(self, field_id):
        sonuc = []
        for kayit in self.kayitlar:
            if kayit.field_id == field_id:
                sonuc.append(kayit)
        return sonuc

#harvest_id ile kaydı siler.
    def delete(self, harvest_id):
        for kayit in self.kayitlar:
            if kayit.harvest_id == harvest_id:
                self.kayitlar.remove(kayit)
                return True
        return False

    def find_id(self, harvest_id):
        for kayit in self.kayitlar:
            if kayit.harvest_id == harvest_id:
                return kayit
            return None

    def urun_liste(self, crop_name):
        hedef = str(crop_name).strip().lower()
        sonuc = []
        for kayit in self.kayitlar:
            if str(kayit.crop_name).strip().lower() == hedef:
                sonuc.append(kayit)
        return sonuc