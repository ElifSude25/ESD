from .base import FieldBase
from .exceptions import InvalidFieldDataError

# Tahıl parseli: tahıl türü ve tohum ihtiyacı ile ayrışır
class GrainField(FieldBase):
    TYPE_KEY="grain"
    EXTRA_FIELDS=("grain_type",)
    YIELD_PER_DECARE_KG=300
    WATER_PER_DECARE_LITERS=5000
    GROWTH_DAYS=180
    SEED_PER_DECARE_KG=20
    WINTER_GRAINS=("buğday","arpa","çavdar")

    # Önce grain_type'ı setter ile doğrular, sonra super().__init__(..., **kwargs) çağırır (hatalı üretimde sayaç artmasın)
    def __init__(self,field_id,name,area_decare,soil_type,grain_type,**kwargs):
        self.grain_type=grain_type
        super().__init__(field_id,name,area_decare,soil_type,**kwargs)

    # Tahıl türünü döndürür
    @property
    def grain_type(self):
        return self._grain_type

    # Metin olmalı ve boş olmamalı; kırpılıp küçük harfe çevrilir; değilse InvalidFieldDataError
    @grain_type.setter
    def grain_type(self, yeni):
        if type(yeni) is not str:
            raise InvalidFieldDataError("grain_type","Tahıl türü metin olmalı.")
        temiz=yeni.strip().lower()
        if not temiz:
            raise InvalidFieldDataError("grain_type","Tahıl türü boş olamaz.")
        self._grain_type=temiz

    # alan * dönüm verimi * toprak verimlilik çarpanı; boşsa 0.0; 2 ondalık
    def estimated_yield_kg(self):
        if self.is_empty():
            return 0.0
        çarpan=self.soil_type.fertility_factor()
        return round(self.area_decare*self.YIELD_PER_DECARE_KG*çarpan,2)

    # alan * dönüm başı su * toprak su çarpanı; boşsa 0.0; 2 ondalık
    def weekly_water_need_liters(self):
        if self.is_empty():
            return 0.0
        çarpan=self.soil_type.water_factor()
        return round(self.area_decare*self.WATER_PER_DECARE_LITERS*çarpan,2)

    # GROWTH_DAYS değerini döndürür
    def growth_days(self):
        return self.GROWTH_DAYS

    # {"grain_type": ...} döndürür
    def extra_info(self):
        return {"grain_type":self.grain_type}

    # Ekim için gereken tohum miktarını (alan * SEED_PER_DECARE_KG) döndürür
    def seed_needed_kg(self):
        return self.area_decare*self.SEED_PER_DECARE_KG

    # Tahıl türü WINTER_GRAINS içindeyse True döndürür
    def is_winter_grain(self):
        return self.grain_type in self.WINTER_GRAINS


# Sebze parseli: haftalık sulama sıklığı ile ayrışır
class VegetableField(FieldBase):
    TYPE_KEY="vegetable"
    EXTRA_FIELDS=("irrigation_frequency",)
    YIELD_PER_DECARE_KG=2500
    WATER_PER_DECARE_LITERS=3000
    GROWTH_DAYS=75
    MAX_FREQUENCY=14

    # Önce irrigation_frequency'yi setter ile doğrular, sonra super().__init__(..., **kwargs)
    def __init__(self,field_id,name,area_decare,soil_type,irrigation_frequency,**kwargs):
        self.irrigation_frequency=irrigation_frequency
        super().__init__(field_id,name,area_decare,soil_type,**kwargs)

    # Haftalık sulama sıklığını döndürür
    @property
    def irrigation_frequency(self):
        return self._irrigation_frequency

    # int (bool değil) ve 1..MAX_FREQUENCY aralığında olmalı; değilse InvalidFieldDataError
    @irrigation_frequency.setter
    def irrigation_frequency(self,yeni):
        if type(yeni) is not int or not 1<=yeni<=self.MAX_FREQUENCY:
            raise InvalidFieldDataError("irrigation_frequency",f"Sulama sıklığı 1 ile {self.MAX_FREQUENCY} arasında olmalı.")
        self._irrigation_frequency=yeni

    # alan * dönüm verimi * toprak verimlilik çarpanı; boşsa 0.0
    def estimated_yield_kg(self):
        if self.is_empty():
            return 0.0
        çarpan=self.soil_type.fertility_factor()
        return round(self.area_decare*self.YIELD_PER_DECARE_KG*çarpan,2)
        
    # alan * dönüm başı su * sulama sıklığı * toprak su çarpanı; boşsa 0.0
    def weekly_water_need_liters(self):
        if self.is_empty():
            return 0.0
        çarpan=self.soil_type.water_factor()
        return round(self.area_decare*self.WATER_PER_DECARE_LITERS*self.irrigation_frequency*çarpan,2)

    # GROWTH_DAYS değerini döndürür
    def growth_days(self):
        return self.GROWTH_DAYS

    # {"irrigation_frequency": ...} döndürür
    def extra_info(self):
        return {"irrigation_frequency":self.irrigation_frequency}

    # Sıklık 5 veya üstündeyse True döndürür (yoğun bakım isteyen parsel)
    def is_high_maintenance(self):
        return self.irrigation_frequency>=5

    # İki sulama arasındaki ortalama günü (7 / sıklık) 1 ondalıkla döndürür
    def next_irrigation_gap_days(self):
        return round(7/self.irrigation_frequency,1)

# Meyve bahçesi: ağaç sayısı ile ayrışır
class OrchardField(FieldBase):
    TYPE_KEY="orchard"
    EXTRA_FIELDS=("tree_count",)
    YIELD_PER_TREE_KG=40
    WATER_PER_TREE_LITERS=150
    GROWTH_DAYS=240

    # Önce tree_count'u setter ile doğrular, sonra super().__init__(..., **kwargs) çağırır
    def __init__(self,field_id,name,area_decare,soil_type,tree_count,**kwargs):
        self.tree_count=tree_count
        super().__init__(field_id,name,area_decare,soil_type,**kwargs)

    # Ağaç sayısını döndürür
    @property
    def tree_count(self):
        return self._tree_count

    # bool olmayan pozitif tam sayı kabul eder; değilse InvalidFieldDataError
    @tree_count.setter
    def tree_count(self,yeni):
        if type(yeni) is bool or type(yeni) is not int or yeni<=0:
            raise InvalidFieldDataError("tree_count","Ağaç sayısı pozitif tam sayı olmalı.")
        self._tree_count=yeni

    # Ağaç sayısı, ağaç başı verim ve toprak verimlilik çarpanıyla tahmini verimi döndürür; boşsa 0.0
    def estimated_yield_kg(self):
        if self.is_empty():
            return 0.0
        carpan=self.soil_type.fertility_factor()
        return round(self.tree_count*self.YIELD_PER_TREE_KG*carpan,2)

    # Ağaç sayısı, ağaç başı su ve toprak su çarpanıyla haftalık su ihtiyacını döndürür; boşsa 0.0
    def weekly_water_need_liters(self):
        if self.is_empty():
            return 0.0
        carpan=self.soil_type.water_factor()
        return round(self.tree_count*self.WATER_PER_TREE_LITERS*carpan,2)

    # GROWTH_DAYS değerini döndürür
    def growth_days(self):
        return self.GROWTH_DAYS

    # {"tree_count": ...} sözlüğünü döndürür
    def extra_info(self):
        return {"tree_count":self.tree_count}

    # Dönüm başına düşen ağaç sayısını 2 ondalık basamakla döndürür
    def trees_per_decare(self):
        return round(self.tree_count/self._area_decare,2)

    # Pozitif tam sayı kadar ağaç ekler ve yeni ağaç sayısını döndürür
    def add_trees(self,amount):
        if type(amount) is bool or type(amount) is not int or amount<=0:
            raise InvalidFieldDataError("amount","Eklenecek ağaç sayısı pozitif tam sayı olmalı.")
        self.tree_count=self.tree_count+amount
        return self.tree_count

    # Geçerli ve mevcut ağaç sayısından az miktarda ağaç çıkarır; tüm ağaçlar silinecekse hata fırlatır
    def remove_trees(self,amount):
        if type(amount) is bool or type(amount) is not int or amount<=0:
            raise InvalidFieldDataError("amount","Çıkarılacak ağaç sayısı pozitif tam sayı olmalı.")
        if amount>=self.tree_count:
            raise InvalidFieldDataError("amount","Tüm ağaçlar silinemez.")
        self.tree_count=self.tree_count-amount
        return self.tree_count