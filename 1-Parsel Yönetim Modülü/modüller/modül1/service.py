import csv
from datetime import date
from .base import FieldBase,FieldStatus
from .fields import GrainField,VegetableField,OrchardField
from .exceptions import FieldError,InvalidFieldDataError,InvalidStatusTransitionError
from .exceptions import FieldOccupiedError,FieldEmptyError

# Parsel iş kuralları servisi (repository'yi dışarıdan alır)
class FieldService:
    SPROUT_DAYS = 7
    FIELD_TYPES = {GrainField.TYPE_KEY: GrainField, VegetableField.TYPE_KEY: VegetableField, OrchardField.TYPE_KEY: OrchardField}

    # Repository None ise ValueError; değilse saklar
    def __init__(self,repository):
        if repository is None:
            raise ValueError("Repository boş olamaz.")
        self._repository=repository
        return 

    # type_key'e karşılık gelen sınıfı döndürür; bilinmiyorsa InvalidFieldDataError
    @classmethod
    def field_class_for(cls,type_key):
        sınıf=cls.FIELD_TYPES.get(type_key)
        if sınıf is None:
            raise InvalidFieldDataError("type_key","Bilinmeyen parsel türü.")
        return sınıf

    # Yeni servis kurar, verileri add_many ile ekler; (servis, hatalar) döndürür
    @classmethod
    def from_data(cls,repository,items):
        servis=cls(repository)
        eklenenler,hatalar=servis.add_many(items)
        return servis,eklenenler,hatalar

    # FieldBase olmayan nesneyi reddeder (InvalidFieldDataError); repository'ye ekler; parseli döndürür
    def add_field(self,field):
        if not isinstance(field,FieldBase):
            raise InvalidFieldDataError("field","FieldBase türünde bir parsel olmalı.")
        self._repository.add(field)
        return field

    # data["type"] ile sınıfı seçip from_dict ile parsel üretir, add_field ile ekler
    def create_field(self,data):
        if type(data) is not dict or "type" not in data:
            raise InvalidFieldDataError("type","Sözlükte parsel türü bulunmalı.")
        sınıf=self.field_class_for(data["type"])
        return self.add_field(sınıf.from_dict(data))

    # Sözlük listesini ekler; hatalıları atlayıp (veri, hata_mesajı) listesine yazar; (eklenenler, hatalılar) döndürür
    def add_many(self,items):
        eklenenler=[]
        hatalılar=[]
        for veri in items:
            try:
                eklenenler.append(self.create_field(veri))
            except FieldError as hata:
                hatalılar.append((veri,str(hata)))
        return eklenenler,hatalılar

    # Parseli siler; doluysa FieldOccupiedError; silinen parseli döndürür
    def remove_field(self,field_id):
        parsel=self._repository.get_by_id(field_id)
        if not parsel.is_empty():
            raise FieldOccupiedError(parsel.field_id,parsel.crop_name)
        return self._repository.remove(field_id)

    # ID ile parseli döndürür; yoksa FieldNotFoundError (repository fırlatır)
    def get_field(self,field_id):
        return self._repository.get_by_id(field_id)

    # Parsele ürün eker (plant çağırır); parseli döndürür
    def plant_crop(self,field_id, crop_name,planting_date=None):
        parsel = self._repository.get_by_id(field_id)
        parsel.plant(crop_name,planting_date)
        return parsel

    # Parselin durumunu verilen duruma çeker (setter kuralları geçerli); parseli döndürür
    def update_status(self,field_id,new_status):
        parsel=self._repository.get_by_id(field_id)
        parsel.status=new_status
        return parsel

    # Bir sonraki aşamaya ilerletir: planted->growing->harvest_ready; boş veya hazır parselde InvalidStatusTransitionError
    def advance_status(self,field_id):
        parsel=self._repository.get_by_id(field_id)
        if parsel.status==FieldStatus.PLANTED:
            parsel.start_growing()
        elif parsel.status==FieldStatus.GROWING:
            parsel.mark_harvest_ready()
        else:
            raise InvalidStatusTransitionError(parsel.status,FieldStatus.EMPTY)
        return parsel

    # Ekim gününe göre durumları otomatik günceller (SPROUT_DAYS / growth_days); değişen field_id listesini döndürür
    def update_statuses_by_date(self,today=None):
        guncellenenler=[]
        for parsel in self._repository.get_all():
            if not parsel.is_irrigable():
                continue
            gecen_gun=parsel.days_since_planting(today)
            if parsel.status==FieldStatus.PLANTED and gecen_gun>=self.SPROUT_DAYS:
                parsel.start_growing()
                guncellenenler.append(parsel.field_id)
            elif parsel.status==FieldStatus.GROWING and gecen_gun>=parsel.growth_days():
                parsel.mark_harvest_ready()
                guncellenenler.append(parsel.field_id)
        return guncellenenler

    # Hasada hazır parseli boşaltır; {"field_id","crop_name","area_decare","estimated_yield_kg"} döndürür (verim boşaltmadan ÖNCE hesaplanır)
    def harvest_field(self,field_id):
        parsel=self.ensure_harvestable(field_id)
        tahmini_verim=parsel.estimated_yield_kg()
        parsel_id=parsel.field_id
        alan=parsel.area_decare
        urun=parsel.harvest()
        return {
            "field_id":parsel_id,
            "crop_name":urun,
            "area_decare":alan,
            "estimated_yield_kg":tahmini_verim}

    # Sulama modülü için: parsel sulanabilir değilse FieldEmptyError; sulanabilirse parseli döndürür
    def ensure_irrigable(self,field_id):
        parsel=self._repository.get_by_id(field_id)
        if not parsel.is_irrigable():
            raise FieldEmptyError(parsel.field_id)
        return parsel

    # Hasat modülü için: parsel hasada hazır değilse InvalidStatusTransitionError; hazırsa parseli döndürür
    def ensure_harvestable(self,field_id):
        parsel=self._repository.get_by_id(field_id)
        if not parsel.is_harvestable():
            raise InvalidStatusTransitionError(parsel.status,FieldStatus.EMPTY)
        return parsel

    # Ürüne göre parselleri listeler (büyük/küçük harf farkı gözetmez)
    def list_by_crop(self,crop_name):
        return self._repository.filter_by_crop(crop_name)

    # Hasada hazır parselleri listeler (repository filtresi ile)
    def list_harvest_ready(self):
        return self._repository.filter_by_status(FieldStatus.HARVEST_READY)

    # Sulanabilir (planted/growing) parselleri listeler
    def list_irrigable(self):
        return [f for f in self._repository.get_all() if f.is_irrigable()]

    # Boş olmayan parsellerin toplam alanını döndürür
    def total_planted_area(self):
        return sum(f.occupied_area() for f in self._repository.get_all())

    # Tüm parsellerin tahmini toplam verimini döndürür (çok biçimlilik: her tür kendi formülüyle)
    def total_estimated_yield(self):
        return sum(f.estimated_yield_kg() for f in self._repository.get_all())

    # Alanı en büyük 'count' parseli büyükten küçüğe döndürür; count pozitif int değilse InvalidFieldDataError
    def largest_fields(self,count=3):
        if type(count) is bool or type(count) is not int or count<=0:
            raise InvalidFieldDataError("count","Adet pozitif bir tam sayı olmalı.")
        sirali=sorted(self._repository.get_all(),key=lambda f:f.area_decare,reverse=True)
        return sirali[:count]

    # Adında metin geçen parselleri döndürür (büyük/küçük harf farkı gözetmez)
    def search_by_name(self,text):
        if type(text) is not str:
            raise InvalidFieldDataError("text","Arama metni metin olmalı.")
        aranan=text.strip().lower()
        return [f for f in self._repository.get_all() if aranan in f.name.lower()]

    # Alanı '1.234,5 dönüm' benzeri okunur metne çevirir
    @staticmethod
    def format_area(area_decare):
        if not FieldBase.is_valid_area(area_decare):
            raise InvalidFieldDataError("area_decare","Geçersiz alan değeri.")
        ondalik=f"{float(area_decare):,.1f}"
        tr_sayi=ondalik.replace(",","X").replace(".",",").replace("X",".")
        return f"{tr_sayi} dönüm"

    # part/total oranını yüzde olarak (1 ondalık) döndürür; total 0 ise 0.0
    @staticmethod
    def percent(part,total):
        if not total:
            return 0.0
        return round((part/total)*100,1)

# Parsel raporlama servisi (repository'yi dışarıdan alır; veriyi değiştirmez)
class FieldReportService:
    # Repository'yi saklar
    def __init__(self,repository): pass

    # Duruma göre parsel sayısı: {"Boş": 2, ...} (FieldStatus.label kullanır)
    def status_summary(self): pass

    # Türe (TYPE_KEY) göre parsel sayısı sözlüğü döndürür
    def type_summary(self): pass

    # Toprak türüne göre parsel sayısı sözlüğü döndürür
    def soil_summary(self): pass

    # {field_id: haftalık su litre} sözlüğü döndürür
    def weekly_water_report(self): pass

    # Her parsel için format_row ile satır listesi döndürür
    def field_lines(self): pass

    # Başlık + satırlar + toplam alan + toplam verim içeren çok satırlı rapor metni döndürür
    def generate_report(self): pass

    # Parselleri csv.writer ile dosyaya yazar (build_header + format_row); OSError'ı yukarı bırakır
    def export_csv(self,path): pass

    # Parseli CSV satırına (liste) çevirir
    @staticmethod
    def format_row(field): pass

    # CSV başlık listesini döndürür
    @staticmethod
    def build_header(): pass