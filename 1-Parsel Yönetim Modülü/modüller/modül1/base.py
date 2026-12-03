from abc import ABC, abstractmethod
from datetime import date
from enum import Enum
from .exceptions import InvalidFieldDataError, InvalidStatusTransitionError
from .exceptions import FieldOccupiedError, FieldEmptyError


# Metinden üye üreten ortak Enum tabanı (FieldStatus ve SoilType kullanır)
class TextEnum(Enum):
    # Metni kırpıp küçültür ve üyeye çevirir; üye gelirse aynen döner; tanınmazsa InvalidFieldDataError
    @classmethod
    def from_text(cls,metin):
        if type(metin) is cls:
            return metin
        if type(metin) is not str:
            raise InvalidFieldDataError(cls.__name__,f"Geçersiz değer tipi:{metin!r}")
        temiz_text=metin.strip().lower()
        for üye in cls:
            if üye.value==temiz_text:
                return üye
        raise InvalidFieldDataError(cls.__name__, f"{metin!r} tanınmıyor. Geçerli: {cls.values()}")

    # Geçerli metin değerlerinin listesini döndürür (hata mesajlarında kullanılır)
    @classmethod
    def values(cls):
        return [üye.value for üye in cls]

# Parselin yaşam döngüsü: empty -> planted -> growing -> harvest_ready -> empty
class FieldStatus(TextEnum):
    EMPTY="empty"
    PLANTED="planted"
    GROWING="growing"
    HARVEST_READY="harvest_ready"

    # Bu durumdan geçilebilecek durumların listesini döndürür (geçiş tablosu)
    def allowed_next(self):
        geçiş_tablosu={
            FieldStatus.EMPTY:[FieldStatus.PLANTED],
            FieldStatus.PLANTED:[FieldStatus.GROWING],
            FieldStatus.GROWING:[FieldStatus.HARVEST_READY],
            FieldStatus.HARVEST_READY:[FieldStatus.EMPTY]
        }
        return geçiş_tablosu[self]

    # Hedef bir FieldStatus ise ve allowed_next içindeyse True, aksi halde False döndürür
    def can_move_to(self,hedef):
        return type(hedef) is FieldStatus and hedef in self.allowed_next()

    # Parselde ürün olan (planted veya growing) durumlar için True döndürür
    def is_active(self):
        return self in (FieldStatus.PLANTED, FieldStatus.GROWING)

    # Durumun Türkçe etiketini döndürür (rapor çıktıları için)
    def label(self):
        etiketler={
            FieldStatus.EMPTY: "Boş",
            FieldStatus.PLANTED: "Ekili",
            FieldStatus.GROWING: "Yetişiyor",
            FieldStatus.HARVEST_READY: "Hasat Hazır"
        }
        return etiketler[self]

# Toprak türleri
class SoilType(TextEnum):
    CLAY="clay"
    SANDY="sandy"
    LOAM="loam"
    SILT="silt"
    CHALKY="chalky"

    # Verimlilik çarpanını döndürür (loam 1.1, sandy 0.8 gibi)
    def fertility_factor(self):
        verimlilik_çarpanları={
            SoilType.CLAY: 1.0,
            SoilType.SANDY: 0.8,
            SoilType.LOAM: 1.1,
            SoilType.SILT: 1.05,
            SoilType.CHALKY: 0.9
        }
        return verimlilik_çarpanları[self]

    # Su ihtiyacı çarpanını döndürür (kum suyu tutmaz: 1.3, kil tutar: 0.8 gibi)
    def water_factor(self):
        su_çarpanları={
            SoilType.CLAY:0.8,
            SoilType.SANDY:1.3,
            SoilType.LOAM:1.0,
            SoilType.SILT:0.9,
            SoilType.CHALKY:1.1
        }
        return su_çarpanları[self]

    # Toprağın Türkçe etiketini döndürür
    def label(self):
        etiketler={
            SoilType.CLAY:"Kil",
            SoilType.SANDY:"Kumlu",
            SoilType.LOAM:"Tınlı",
            SoilType.SILT:"Siltli",
            SoilType.CHALKY:"Kireçli"
        }
        return etiketler[self]

# Tüm parsel türlerinin soyut atası; ortak alanları ve durum yaşam döngüsünü yönetir
class FieldBase(ABC):
    MIN_AREA=0.1
    MAX_AREA=100000
    MAX_NAME_LENGTH=60
    TYPE_KEY="field"
    EXTRA_FIELDS=()
    total_created=0

    # Ortak alanları setter/static metotlarla doğrulayarak kurar; _restore_state çağırır; sayacı en sonda artırır
    def __init__(self, field_id, name, area_decare, soil_type, crop_name=None, status=FieldStatus.EMPTY, planted_on=None):
        self._field_id=self.validate_field_id(field_id)
        self.name=name
        self.area_decare=area_decare
        self.soil_type=soil_type
        self._history=[]
        self._restore_state(crop_name, status, planted_on)
        FieldBase.total_created+=1

    # crop_name/status/planted_on tutarlılığını denetleyip doğrudan iç alanlara yazar (boş parselde ürün olamaz, ekili parselde ürün şart)
    def _restore_state(self,ekin_adı,durum,ekim_tarihi):
        durum=FieldStatus.from_text(durum)
        if durum==FieldStatus.EMPTY:
            if ekin_adı is not None or ekim_tarihi is not None:
                raise InvalidFieldDataError("status","Boş parselde ürün ve ekim tarihi olamaz.")
            self._crop_name=None
            self._planted_on=None
        else:
            self._crop_name=self.validate_crop_name(ekin_adı)
            self._planted_on=self.validate_date(ekim_tarihi) if ekim_tarihi is not None else date.today()
        self._status=durum

    # field_id değerini döndürür (salt okunur, setter yok)
    @property
    def field_id(self):
        return self._field_id

    # Parsel adını döndürür
    @property
    def name(self):
        return self._name

    # Adı kırparak atar; metin değilse, boşsa veya MAX_NAME_LENGTH'ten uzunsa InvalidFieldDataError
    @name.setter
    def name(self,yeni_ad):
        if type(yeni_ad) is not str:
            raise InvalidFieldDataError("name","Parsel adı metin olmalı.")
        kırpılmış=yeni_ad.strip()
        if not kırpılmış or len(kırpılmış)>self.MAX_NAME_LENGTH:
            raise InvalidFieldDataError("name",f"Parsel adı boş veya {self.MAX_NAME_LENGTH} karakterden uzun olamaz.")
        self._name=kırpılmış

    # Alanı (dönüm) döndürür
    @property
    def area_decare(self):
        return self._area_decare

    # Alan sayı (bool değil) ve MIN_AREA..MAX_AREA aralığında olmalı; değilse InvalidFieldDataError; float saklanır
    @area_decare.setter
    def area_decare(self,yeni_alan):
        if not self.is_valid_area(yeni_alan):
            raise InvalidFieldDataError("area_decare",f"Alan {self.MIN_AREA}-{self.MAX_AREA} dönüm aralığında olmalı.")
        self._area_decare=float(yeni_alan)

    # Toprak türünü (SoilType) döndürür
    @property
    def soil_type(self):
        return self._soil_type

    # SoilType veya metin kabul eder (SoilType.from_text); diğer tiplerde InvalidFieldDataError
    @soil_type.setter
    def soil_type(self,yeni_toprak):
        self._soil_type=SoilType.from_text(yeni_toprak)

    # Ekili ürün adını döndürür (boşsa None; yalnızca plant/harvest ile değişir, setter yok)
    @property
    def crop_name(self):
        return self._crop_name

    # Ekim tarihini döndürür (boşsa None; setter yok)
    @property
    def planted_on(self):
        return self._planted_on

    # Durumu (FieldStatus) döndürür
    @property
    def status(self):
        return self._status

    # Metin/FieldStatus kabul eder; can_move_to False ise InvalidStatusTransitionError; başarılıysa _record_change çağırır
    @status.setter
    def status(self,yeni_durum):
        hedef=FieldStatus.from_text(yeni_durum)
        önceki=self._status
        if not önceki.can_move_to(hedef):
            raise InvalidStatusTransitionError(önceki,hedef)
        self._status=hedef
        self._record_change(önceki,hedef)

    # Durum değişim geçmişini tuple olarak döndürür (iç liste dışarı sızmaz)
    @property
    def history(self):
        return tuple(self._history)

    # Tahmini toplam verimi kg olarak döndürür; boş parselde 0.0
    @abstractmethod
    def estimated_yield_kg(self):
        pass

    # Haftalık toplam su ihtiyacını litre olarak döndürür; boş parselde 0.0
    @abstractmethod
    def weekly_water_need_liters(self):
        pass

    # Ekimden hasada kadar geçen gün sayısını döndürür
    @abstractmethod
    def growth_days(self):
        pass

    # Alt sınıfa özgü ek alanları sözlük olarak döndürür
    @abstractmethod
    def extra_info(self):
        pass

    # field_id boş/metin değilse InvalidFieldDataError; değilse kırpılmış hâlini döndürür
    @staticmethod
    def validate_field_id(kimlik):
        if type(kimlik) is not str:
            raise InvalidFieldDataError("field_id", "Boş olmayan metin olmalı")
        kırpılmış=kimlik.strip()
        if not kırpılmış:
            raise InvalidFieldDataError("field_id", "Boş olmayan metin olmalı")
        return kırpılmış

    # Ürün adı boş/metin değilse InvalidFieldDataError; değilse kırpılmış hâlini döndürür
    @staticmethod
    def validate_crop_name(ekin_adı):
        if type(ekin_adı) is not str:
            raise InvalidFieldDataError("crop_name", "Boş olmayan metin olmalı")
        kırpılmış=ekin_adı.strip()
        if not kırpılmış:
            raise InvalidFieldDataError("crop_name", "Boş olmayan metin olmalı")
        return kırpılmış

    # date nesnesini veya 'YYYY-AA-GG' metnini date'e çevirir; geçersizse InvalidFieldDataError
    @staticmethod
    def validate_date(değer):
        if type(değer) is date:
            return değer
        if type(değer) is str:
            try:
                yıl,ay,gün=map(int,değer.split("-"))
                return date(yıl,ay,gün)
            except Exception:
                raise InvalidFieldDataError("date", f"'YYYY-AA-GG' biçiminde olmalı: {değer!r}")
        raise InvalidFieldDataError("date", f"Tarih veya metin olmalı: {değer!r}")

    # Dönümü hektara çevirir (1 hektar = 10 dönüm), 2 ondalığa yuvarlar
    @staticmethod
    def decare_to_hectare(alan):
        if not FieldBase.is_valid_area(alan):
            raise InvalidFieldDataError("area_decare", "Geçersiz alan değeri")
        return round(float(alan)/10,2)

    # Değer sayı (bool değil) ve MIN_AREA..MAX_AREA aralığındaysa True döndürür
    @staticmethod
    def is_valid_area(değer):
        if type(değer) is bool or type(değer) not in (int,float):
            return False
        return FieldBase.MIN_AREA <= değer <= FieldBase.MAX_AREA

    # Sözlükten ortak alanları ayıklayıp kwargs sözlüğü döndürür; zorunlu anahtar eksikse InvalidFieldDataError
    @staticmethod
    def _common_args(veri):
        if type(veri) is not dict:
            raise InvalidFieldDataError("data","Veri bir sözlük olmalı.")
        zorunlular=("field_id","name","area_decare","soil_type")
        for a in zorunlular:
            if a not in veri:
                raise InvalidFieldDataError(a,"Zorunlu alan eksik.")
        return {
            "field_id":veri["field_id"],
            "name":veri["name"],
            "area_decare":veri["area_decare"],
            "soil_type":veri["soil_type"],
            "crop_name":veri.get("crop_name"),
            "status":veri.get("status",FieldStatus.EMPTY),
            "planted_on":veri.get("planted_on")
        }

    # Sözlükten nesne üretir: ortak alanlar + cls.EXTRA_FIELDS; eksik anahtarda InvalidFieldDataError
    @classmethod
    def from_dict(cls,veri):
        ortak_alanlar=cls._common_args(veri)
        for ek in cls.EXTRA_FIELDS:
            if ek not in veri:
                raise InvalidFieldDataError(ek,"Zorunlu alt sınıf alanı eksik.")
            ortak_alanlar[ek]=veri[ek]
        return cls(**ortak_alanlar)

    # Şimdiye kadar başarıyla oluşturulan parsel sayısını döndürür (FieldBase.total_created)
    @classmethod
    def get_total_created(cls):
        return FieldBase.total_created

    # Sayacı sıfırlar (testlerde kullanılır)
    @classmethod
    def reset_counter(cls):
        FieldBase.total_created=0

    # Parsel boşsa True döndürür
    def is_empty(self):
        return self._status==FieldStatus.EMPTY

    # Parsel sulanabilir (planted/growing) ise True döndürür
    def is_irrigable(self):
        return self._status.is_active()

    # Parsel hasada hazırsa True döndürür
    def is_harvestable(self):
        return self._status==FieldStatus.HARVEST_READY

    # Parsel doluysa alanını, boşsa 0.0 döndürür (toplam ekili alan hesabı için)
    def occupied_area(self):
        return 0.0 if self.is_empty() else self._area_decare

    # Boş parsele ürün eker; dolu ise FieldOccupiedError; tarih verilmezse bugün; durumu PLANTED yapar
    def plant(self, crop_name, planting_date=None):
        if not self.is_empty():
            raise FieldOccupiedError(self._field_id,self._crop_name)
        temiz_ürün=self.validate_crop_name(crop_name)
        ekim_tarihi=self.validate_date(planting_date) if planting_date is not None else date.today()
        self._crop_name=temiz_ürün
        self._planted_on=ekim_tarihi
        self.status=FieldStatus.PLANTED

    # PLANTED -> GROWING geçişini yapar
    def start_growing(self):
        self.status=FieldStatus.GROWING

    # GROWING -> HARVEST_READY geçişini yapar
    def mark_harvest_ready(self):
        self.status=FieldStatus.HARVEST_READY

    # Hasada hazır parseli boşaltır; ürün adını döndürür; hazır değilse InvalidStatusTransitionError
    def harvest(self):
        if not self.is_harvestable():
            raise InvalidStatusTransitionError(self._status,FieldStatus.EMPTY)
        hasat_edilen_ürün=self._crop_name
        self._crop_name=None
        self._planted_on=None
        self.status=FieldStatus.EMPTY
        return hasat_edilen_ürün

    # Ekimden bugüne (veya verilen güne) kaç gün geçtiğini döndürür; boşsa FieldEmptyError
    def days_since_planting(self,today=None):
        if self.is_empty() or self._planted_on is None:
            raise FieldEmptyError(self._field_id)
        hedef_gün=self.validate_date(today) if today is not None else date.today()
        gün_farkı=(hedef_gün - self._planted_on).days
        return max(0,gün_farkı)

    # (eski, yeni) durum metinlerini geçmiş listesine ekler
    def _record_change(self,eski,yeni):
        self._history.append((eski.value,yeni.value))

    # Verilen gün sayısı için su ihtiyacını hesaplar; gün pozitif değilse InvalidFieldDataError
    def water_need_for(self,günler):
        if type(günler) is bool or type(günler) is not int or günler <=0:
            raise InvalidFieldDataError("days","Gün sayısı pozitif olmalı.")
        haftalık_su=self.weekly_water_need_liters()
        return (haftalık_su/7)*günler

    # Tüm alanları (TYPE_KEY dâhil; enum'lar metin) sözlüğe çevirir ve extra_info() ile birleştirir
    def to_dict(self):
        parsel_sözlüğü={
            "type":self.TYPE_KEY,
            "field_id":self._field_id,
            "name":self._name,
            "area_decare":self._area_decare,
            "soil_type":self._soil_type.value,
            "crop_name":self._crop_name,
            "status":self._status.value,
            "planted_on":self._planted_on.isoformat() if self._planted_on else None,
            }
        parsel_sözlüğü.update(self.extra_info())
        return parsel_sözlüğü

    # Tek satırlık özet metin döndürür: id | ad | alan | toprak | ürün | durum
    def describe(self):
        ürün=self._crop_name if self._crop_name else "-"
        return(
            f"{self._field_id} | {self._name} | {self._area_decare} dönüm | "
            f"{self._soil_type.label()} | {ürün} | {self._status.label()}"
        )

    # Kullanıcıya gösterilecek kısa metni döndürür
    def __str__(self):
        return self.describe()

    # Geliştiriciye yönelik gösterimi döndürür: GrainField('P-001', 'Kuzey', 120.0 dönüm)
    def __repr__(self):
        return f"{type(self).__name__}({self._field_id!r}, {self._name!r}, {self._area_decare} dönüm)"

    # FieldBase değilse NotImplemented; aksi halde field_id eşitliği
    def __eq__(self,diğer):
        if not isinstance(diğer,FieldBase):
            return NotImplemented
        return self._field_id==diğer._field_id

    # field_id'nin hash'ini döndürür (__eq__ ile uyumlu olmak zorunda)
    def __hash__(self):
        return hash(self._field_id)

    # Alana göre küçüktür; FieldBase değilse NotImplemented (sorted için)
    def __lt__(self,diğer):
        if not isinstance(diğer,FieldBase):
            return NotImplemented
        return self._area_decare<diğer._area_decare