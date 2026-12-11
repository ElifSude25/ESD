import json
from .base import FieldBase, FieldStatus, SoilType
from .exceptions import DuplicateFieldError, FieldNotFoundError, InvalidFieldDataError

# Parsel kayıtlarını bellekte (sözlükte) yöneten repository; JSON'a yazıp okuyabilir
class FieldRepository:
    # Boş sözlük kurar; verilen parselleri add ile ekler (veri dışarıdan gelir)
    def __init__(self,fields=()):
        self._fields={}
        for field in fields:
            self.add(field)

    # FieldBase değilse InvalidFieldDataError; ID varsa DuplicateFieldError; ekler
    def add(self,field):
        if not isinstance(field,FieldBase):
            raise InvalidFieldDataError("field","FieldBase türünde bir parsel olmalı.")
        if field.field_id in self._fields:
            raise DuplicateFieldError(field.field_id)
        self._fields[field.field_id]=field

    # ID ile siler; yoksa FieldNotFoundError; silinen parseli döndürür
    def remove(self,field_id):
        if field_id not in self._fields:
            raise FieldNotFoundError(field_id)
        return self._fields.pop(field_id)

    # ID ile bulur; yoksa FieldNotFoundError
    def get_by_id(self,field_id):
        if field_id not in self._fields:
            raise FieldNotFoundError(field_id)
        return self._fields[field_id]

    # ID ile bulur; yoksa None döndürür (hata fırlatmaz)
    def find_by_id(self,field_id):
        return self._fields.get(field_id)

    # ID kayıtlı mı
    def exists(self,field_id):
        return field_id in self._fields

    # Tüm parselleri liste olarak döndürür
    def get_all(self):
        return list(self._fields.values())

    # Kayıt sayısını döndürür
    def count(self):
        return len(self._fields)

    # Tüm kayıtları siler
    def clear(self):
        return self._fields.clear()

    # Duruma göre filtreler; metin de kabul eder (FieldStatus.from_text)
    def filter_by_status(self,status):
        hedef=FieldStatus.from_text(status)
        return [f for f in self._fields.values() if f.status==hedef]

    # Toprak türüne göre filtreler; metin de kabul eder (SoilType.from_text)
    def filter_by_soil_type(self,soil_type):
        hedef=SoilType.from_text(soil_type)
        return [f for f in self._fields.values() if f.soil_type==hedef]

    # Ürün adına göre filtreler (büyük/küçük harf farkı gözetmez)
    def filter_by_crop(self,crop_name):
        hedef=FieldBase.validate_crop_name(crop_name).lower()
        return [
            f for f in self._fields.values()
            if f.crop_name is not None and f.crop_name.lower()==hedef
            ]

    # Verilen sınıfın (örn. GrainField) örneklerini döndürür (isinstance)
    def filter_by_type(self,field_class):
        return [f  for f in self._fields.values() if isinstance(f,field_class)]

    # Alanı en az min_area olan parselleri döndürür
    def filter_by_min_area(self,min_area):
        return [f for f in self._fields.values() if f.area_decare>=min_area]

    # len(repo) kayıt sayısını döndürür
    def __len__(self):
        return self.count()

    # for f in repo ile parseller üzerinde gezinir
    def __iter__(self):
        return iter(self.get_all())

    # 'P-001' in repo ile ID kontrolü yapar
    def __contains__(self,field_id):
        return self.exists(field_id)

    # Tüm parselleri to_dict ile JSON dosyasına yazar (ensure_ascii=False, indent=2)
    def save_to_json(self,path):
        veri=[f.to_dict() for f in self._fields.values()]
        with open(path,"w",encoding="utf-8") as dosya:
            json.dump(veri,dosya,ensure_ascii=False,indent=2)

    # JSON'dan repository kurar; type_registry {"grain": GrainField, ...} dışarıdan verilir (döngüsel import olmasın)
    @classmethod
    def load_from_json(cls,path,type_registry):
        kayitlar=cls.read_json_file(path)
        if not isinstance(kayitlar, list):
            raise InvalidFieldDataError("json","JSON kök yapısı liste olmalıdır.")
        repo=cls()
        for item in kayitlar:
            tur=item.get("type")
            field_cls=type_registry.get(tur)
            if field_cls is None:
                raise InvalidFieldDataError("type",f"Bilinmeyen parsel türü:{tur}")
            if hasattr(field_cls,"from_dict"):
                field=field_cls.from_dict(item)
            else:
                field=field_cls(**{k:v for k,v in item.items() if k!="type"})
            repo.add(field)
        return repo

    # JSON dosyasını okur; dosya yoksa FileNotFoundError'ı, bozuksa InvalidFieldDataError'ı yukarı bırakır
    @staticmethod
    def read_json_file(path):
        with open(path,"r",encoding="utf-8") as dosya:
            try:
                return json.load(dosya)
            except json.JSONDecodeError as exc:
                raise InvalidFieldDataError("json","Bozuk JSON dosyası.") from exc

    # Listeyi anahtar fonksiyonuna göre gruplayıp {anahtar: [öğeler]} döndürür
    @staticmethod
    def group_by(items,key_func):
        gruplar={}
        for item in items:
            anahtar=key_func(item)
            gruplar.setdefault(anahtar,[]).append(item)
        return gruplar