#Hasat kayıtlarını bellekte saklayan ve fitreleyen depo sınıfı.
class HarvestRepository:
    def __init__(self):
        self.records= []

#Yeni bir hasat kaydını listeye ekler.
    def add(self, record):
        if self.find_by_id(record.harvest_id) is not None:
            raise ValueError(f"Kayitta zaten var.")
        self.records.append(record)

#tüm hasat kayıtlarını listeler
    def list_all(self):
        return list(self.records)

#İstenen durumdaki hasat kayıtlarını döndürür.
    def list_by_status(self, status):
        sonuc = []
        for record in self.records:
            if record.status == status:
                sonuc.append(record)
        return sonuc

#Belirtilen tarlaya ait hasat kayıtlarını döndürür field_id kullanarak.
    def field_id_list(self, field_id):
        sonuc = []
        for kayit in self.records:
            if kayit.field_id == field_id:
                sonuc.append(kayit)
        return sonuc

#harvest_id ile kaydı siler.
    def remove(self, harvest_id):
        for kayit in self.records:
            if kayit.harvest_id == harvest_id:
                self.records.remove(kayit)
                return True
        return False

#harvest_id ile kayit bulur
    def find_harvest_id(self, harvest_id):
        for kayit in self.records:
            if kayit.harvest_id == harvest_id:
                return kayit
        return None

#Urun adina gore kayit bulur
    def find_crop(self, crop_name):
        hedef = str(crop_name).strip().lower()
        sonuc = []
        for kayit in self.records:
            if str(kayit.crop_name).strip().lower() == hedef:
                sonuc.append(kayit)
        return sonuc

#Kayit listesiyle yeni bir repository kurar
    @classmethod
    def from_records(cls, records):
        repository = cls()
        for record in records:
            repository.add(record)
        return repository

#Belirtilen tarlaya ait hasat kayitlarini dondurur.
    def filter_by_field(self, field_id):
        result = []
        for record in self.records:
            if record.field_id == field_id:
                result.append(record)
        return result