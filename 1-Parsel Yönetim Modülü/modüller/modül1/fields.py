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
    WINTER_GRAINS=("buğday", "arpa", "çavdar")

    # Önce grain_type'ı setter ile doğrular, sonra super().__init__(..., **kwargs) çağırır (hatalı üretimde sayaç artmasın)
    def __init__(self, field_id, name, area_decare, soil_type, grain_type, **kwargs):
        self.grain_type = grain_type
        super().__init__(field_id, name, area_decare, soil_type, **kwargs)

    # Tahıl türünü döndürür
    @property
    def grain_type(self):
        return self._grain_type

    # Metin olmalı ve boş olmamalı; kırpılıp küçük harfe çevrilir; değilse InvalidFieldDataError
    @grain_type.setter
    def grain_type(self, yeni):
        if type(yeni) is not str:
            raise InvalidFieldDataError("grain_type", "Tahıl türü metin olmalı.")
        temiz = yeni.strip().lower()
        if not temiz:
            raise InvalidFieldDataError("grain_type", "Tahıl türü boş olamaz.")
        self._grain_type = temiz

    # alan * dönüm verimi * toprak verimlilik çarpanı; boşsa 0.0; 2 ondalık
    def estimated_yield_kg(self):
        if self.is_empty():
            return 0.0
        çarpan = self.soil_type.fertility_factor()
        return round(self.area_decare * self.YIELD_PER_DECARE_KG * çarpan, 2)

    # alan * dönüm başı su * toprak su çarpanı; boşsa 0.0; 2 ondalık
    def weekly_water_need_liters(self): pass

    # GROWTH_DAYS değerini döndürür
    def growth_days(self): pass

    # {"grain_type": ...} döndürür
    def extra_info(self): pass

    # Ekim için gereken tohum miktarını (alan * SEED_PER_DECARE_KG) döndürür
    def seed_needed_kg(self): pass

    # Tahıl türü WINTER_GRAINS içindeyse True döndürür
    def is_winter_grain(self): pass


# Sebze parseli: haftalık sulama sıklığı ile ayrışır
class VegetableField(FieldBase):
    TYPE_KEY = "vegetable"
    EXTRA_FIELDS = ("irrigation_frequency",)
    YIELD_PER_DECARE_KG = 2500
    WATER_PER_DECARE_LITERS = 3000
    GROWTH_DAYS = 75
    MAX_FREQUENCY = 14

    # Önce irrigation_frequency'yi setter ile doğrular, sonra super().__init__(..., **kwargs)
    def __init__(self, field_id, name, area_decare, soil_type, irrigation_frequency, **kwargs): pass

    # Haftalık sulama sıklığını döndürür
    @property
    def irrigation_frequency(self): pass

    # int (bool değil) ve 1..MAX_FREQUENCY aralığında olmalı; değilse InvalidFieldDataError
    @irrigation_frequency.setter
    def irrigation_frequency(self, yeni): pass

    # alan * dönüm verimi * toprak verimlilik çarpanı; boşsa 0.0
    def estimated_yield_kg(self): pass

    # alan * dönüm başı su * sulama sıklığı * toprak su çarpanı; boşsa 0.0
    def weekly_water_need_liters(self): pass

    # GROWTH_DAYS değerini döndürür
    def growth_days(self): pass

    # {"irrigation_frequency": ...} döndürür
    def extra_info(self): pass

    # Sıklık 5 veya üstündeyse True döndürür (yoğun bakım isteyen parsel)
    def is_high_maintenance(self): pass

    # İki sulama arasındaki ortalama günü (7 / sıklık) 1 ondalıkla döndürür
    def next_irrigation_gap_days(self): pass


# Meyve bahçesi: ağaç sayısı ile ayrışır
class OrchardField(FieldBase):
    TYPE_KEY = "orchard"
    EXTRA_FIELDS = ("tree_count",)
    YIELD_PER_TREE_KG = 40
    WATER_PER_TREE_LITERS = 150
    GROWTH_DAYS = 240

    # Önce tree_count'u setter ile doğrular, sonra super().__init__(..., **kwargs)
    def __init__(self, field_id, name, area_decare, soil_type, tree_count, **kwargs): pass

    # Ağaç sayısını döndürür
    @property
    def tree_count(self): pass

    # int (bool değil) ve pozitif olmalı; değilse InvalidFieldDataError
    @tree_count.setter
    def tree_count(self, yeni): pass

    # ağaç sayısı * ağaç başı verim * toprak verimlilik çarpanı; boşsa 0.0
    def estimated_yield_kg(self): pass

    # ağaç sayısı * ağaç başı su * toprak su çarpanı; boşsa 0.0
    def weekly_water_need_liters(self): pass

    # GROWTH_DAYS değerini döndürür
    def growth_days(self): pass

    # {"tree_count": ...} döndürür
    def extra_info(self): pass

    # Dönüm başına düşen ağaç sayısını (2 ondalık) döndürür
    def trees_per_decare(self): pass

    # Ağaç ekler; miktar pozitif int değilse InvalidFieldDataError; yeni sayıyı döndürür
    def add_trees(self, amount): pass

    # Ağaç çıkarır; miktar geçersizse veya tüm ağaçlar silinecekse InvalidFieldDataError
    def remove_trees(self, amount): pass