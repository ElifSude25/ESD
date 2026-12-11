import json
from .exceptions import DuplicateError, DataError
from .subclasses import GrainHarvest, VegetableHarvest, FruitHarvest
#Hasat kayıtlarını bellekte saklayan ve fitreleyen depo sınıfı.
class HarvestRepository:
    def __init__(self):
        self.records= []

#Yeni bir hasat kaydını listeye ekler.
    def add(self, record):
        if self.find_harvest_id(record.harvest_id) is not None:
            raise DuplicateError(f"Kayitta zaten var.")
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

  #Kayitlari JSON dosyasina kaydeder
    def save_to_json(self, file_path):
        payload = []
        for record in self.records:
            item = record.to_dict()
            item["type"] = type(record).__name__
            payload.append(item)
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)

#JSON dosyasindan yeni repository olusturur
    @classmethod
    def load_from_json(cls, file_path):
        type_map = {"GrainHarvest": GrainHarvest, "VegetableHarvest": VegetableHarvest, "FruitHarvest": FruitHarvest}
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                payload = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            raise DataError(f"JSON dosyasi okunamadi: {error}")
        if not isinstance(payload, list):
            raise DataError("JSON icerigi liste olmali")
        records = []
        for item in payload:
            data = dict(item)
            class_name = data.pop("type", None)
            target_cls = type_map.get(class_name)
            if target_cls is None:
                raise DataError(f"Gecersiz hasat turu: {class_name}")
            records.append(target_cls.from_dict(data))
        return cls.from_records(records)  

    #Belirtilen miktardan fazla kalan urunu olan kayitlari listeler
    def filter_by_min_remaining(self, min_kg):
        result = []
        for record in self.records:
            if record.remaining_kg >= min_kg:
                result.append(record)
        return result

#Belirtilen durumdaki tum kayitlari depodan toplu siler
    def remove_by_status(self, status):
        kept = []
        removed_count = 0
        for record in self.records:
            if record.status == status:
                removed_count += 1
            else:
                kept.append(record)
        self.records = kept
        return removed_count

#Repository icindeki toplam kayit sayisini dondurur
    def count(self):
        return len(self.records)