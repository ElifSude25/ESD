from abc import ABC, abstractmethod
from datetime import date
from enum import Enum
from .exceptions import InvalidFieldDataError, InvalidStatusTransitionError
from .exceptions import FieldOccupiedError, FieldEmptyError


# Metinden üye üreten ortak Enum tabanı (FieldStatus ve SoilType kullanır)
class TextEnum(Enum):
    # Metni kırpıp küçültür ve üyeye çevirir; üye gelirse aynen döner; tanınmazsa InvalidFieldDataError
    @classmethod
    def from_text(cls, text): pass

    # Geçerli metin değerlerinin listesini döndürür (hata mesajlarında kullanılır)
    @classmethod
    def values(cls): pass


# Parselin yaşam döngüsü: empty -> planted -> growing -> harvest_ready -> empty
class FieldStatus(TextEnum):
    EMPTY = "empty"
    PLANTED = "planted"
    GROWING = "growing"
    HARVEST_READY = "harvest_ready"

    # Bu durumdan geçilebilecek durumların listesini döndürür (geçiş tablosu)
    def allowed_next(self): pass

    # Hedef bir FieldStatus ise ve allowed_next içindeyse True, aksi halde False döndürür
    def can_move_to(self, target): pass

    # Parselde ürün olan (planted veya growing) durumlar için True döndürür
    def is_active(self): pass

    # Durumun Türkçe etiketini döndürür (rapor çıktıları için)
    def label(self): pass


# Toprak türleri
class SoilType(TextEnum):
    CLAY = "clay"
    SANDY = "sandy"
    LOAM = "loam"
    SILT = "silt"
    CHALKY = "chalky"

    # Verimlilik çarpanını döndürür (loam 1.1, sandy 0.8 gibi)
    def fertility_factor(self): pass

    # Su ihtiyacı çarpanını döndürür (kum suyu tutmaz: 1.3, kil tutar: 0.8 gibi)
    def water_factor(self): pass

    # Toprağın Türkçe etiketini döndürür
    def label(self): pass


# Tüm parsel türlerinin soyut atası; ortak alanları ve durum yaşam döngüsünü yönetir
class FieldBase(ABC):
    MIN_AREA = 0.1
    MAX_AREA = 100000
    MAX_NAME_LENGTH = 60
    TYPE_KEY = "field"
    EXTRA_FIELDS = ()
    total_created = 0

    # Ortak alanları setter/static metotlarla doğrulayarak kurar; _restore_state çağırır; sayacı en sonda artırır
    def __init__(self, field_id, name, area_decare, soil_type, crop_name=None, status=FieldStatus.EMPTY, planted_on=None): pass

    # crop_name/status/planted_on tutarlılığını denetleyip doğrudan iç alanlara yazar (boş parselde ürün olamaz, ekili parselde ürün şart)
    def _restore_state(self, crop_name, status, planted_on): pass

    # field_id değerini döndürür (salt okunur, setter yok)
    @property
    def field_id(self): pass

    # Parsel adını döndürür
    @property
    def name(self): pass

    # Adı kırparak atar; metin değilse, boşsa veya MAX_NAME_LENGTH'ten uzunsa InvalidFieldDataError
    @name.setter
    def name(self, yeni): pass

    # Alanı (dönüm) döndürür
    @property
    def area_decare(self): pass

    # Alan sayı (bool değil) ve MIN_AREA..MAX_AREA aralığında olmalı; değilse InvalidFieldDataError; float saklanır
    @area_decare.setter
    def area_decare(self, yeni): pass

    # Toprak türünü (SoilType) döndürür
    @property
    def soil_type(self): pass

    # SoilType veya metin kabul eder (SoilType.from_text); diğer tiplerde InvalidFieldDataError
    @soil_type.setter
    def soil_type(self, yeni): pass

    # Ekili ürün adını döndürür (boşsa None; yalnızca plant/harvest ile değişir, setter yok)
    @property
    def crop_name(self): pass

    # Ekim tarihini döndürür (boşsa None; setter yok)
    @property
    def planted_on(self): pass

    # Durumu (FieldStatus) döndürür
    @property
    def status(self): pass

    # Metin/FieldStatus kabul eder; can_move_to False ise InvalidStatusTransitionError; başarılıysa _record_change çağırır
    @status.setter
    def status(self, yeni): pass

    # Durum değişim geçmişini tuple olarak döndürür (iç liste dışarı sızmaz)
    @property
    def history(self): pass

    # Tahmini toplam verimi kg olarak döndürür; boş parselde 0.0
    @abstractmethod
    def estimated_yield_kg(self): pass

    # Haftalık toplam su ihtiyacını litre olarak döndürür; boş parselde 0.0
    @abstractmethod
    def weekly_water_need_liters(self): pass

    # Ekimden hasada kadar geçen gün sayısını döndürür
    @abstractmethod
    def growth_days(self): pass

    # Alt sınıfa özgü ek alanları sözlük olarak döndürür
    @abstractmethod
    def extra_info(self): pass

    # field_id boş/metin değilse InvalidFieldDataError; değilse kırpılmış hâlini döndürür
    @staticmethod
    def validate_field_id(field_id): pass

    # Ürün adı boş/metin değilse InvalidFieldDataError; değilse kırpılmış hâlini döndürür
    @staticmethod
    def validate_crop_name(crop_name): pass

    # date nesnesini veya 'YYYY-AA-GG' metnini date'e çevirir; geçersizse InvalidFieldDataError
    @staticmethod
    def validate_date(value): pass

    # Dönümü hektara çevirir (1 hektar = 10 dönüm), 2 ondalığa yuvarlar
    @staticmethod
    def decare_to_hectare(area_decare): pass

    # Değer sayı (bool değil) ve MIN_AREA..MAX_AREA aralığındaysa True döndürür
    @staticmethod
    def is_valid_area(value): pass

    # Sözlükten ortak alanları ayıklayıp kwargs sözlüğü döndürür; zorunlu anahtar eksikse InvalidFieldDataError
    @staticmethod
    def _common_args(data): pass

    # Sözlükten nesne üretir: ortak alanlar + cls.EXTRA_FIELDS; eksik anahtarda InvalidFieldDataError
    @classmethod
    def from_dict(cls, data): pass

    # Şimdiye kadar başarıyla oluşturulan parsel sayısını döndürür (FieldBase.total_created)
    @classmethod
    def get_total_created(cls): pass

    # Sayacı sıfırlar (testlerde kullanılır)
    @classmethod
    def reset_counter(cls): pass

    # Parsel boşsa True döndürür
    def is_empty(self): pass

    # Parsel sulanabilir (planted/growing) ise True döndürür
    def is_irrigable(self): pass

    # Parsel hasada hazırsa True döndürür
    def is_harvestable(self): pass

    # Parsel doluysa alanını, boşsa 0.0 döndürür (toplam ekili alan hesabı için)
    def occupied_area(self): pass

    # Boş parsele ürün eker; dolu ise FieldOccupiedError; tarih verilmezse bugün; durumu PLANTED yapar
    def plant(self, crop_name, planting_date=None): pass

    # PLANTED -> GROWING geçişini yapar
    def start_growing(self): pass

    # GROWING -> HARVEST_READY geçişini yapar
    def mark_harvest_ready(self): pass

    # Hasada hazır parseli boşaltır; ürün adını döndürür; hazır değilse InvalidStatusTransitionError
    def harvest(self): pass

    # Ekimden bugüne (veya verilen güne) kaç gün geçtiğini döndürür; boşsa FieldEmptyError
    def days_since_planting(self, today=None): pass

    # (eski, yeni) durum metinlerini geçmiş listesine ekler
    def _record_change(self, old, new): pass

    # Verilen gün sayısı için su ihtiyacını hesaplar; gün pozitif değilse InvalidFieldDataError
    def water_need_for(self, days): pass

    # Tüm alanları (TYPE_KEY dâhil; enum'lar metin) sözlüğe çevirir ve extra_info() ile birleştirir
    def to_dict(self): pass

    # Tek satırlık özet metin döndürür: id | ad | alan | toprak | ürün | durum
    def describe(self): pass

    # Kullanıcıya gösterilecek kısa metni döndürür
    def __str__(self): pass

    # Geliştiriciye yönelik gösterimi döndürür: GrainField('P-001', 'Kuzey', 120.0 dönüm)
    def __repr__(self): pass

    # FieldBase değilse NotImplemented; aksi halde field_id eşitliği
    def __eq__(self, other): pass

    # field_id'nin hash'ini döndürür (__eq__ ile uyumlu olmak zorunda)
    def __hash__(self): pass

    # Alana göre küçüktür; FieldBase değilse NotImplemented (sorted için)
    def __lt__(self, other): pass