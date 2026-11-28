# İş kuralları, ekim, durum geçişi, alan ve hasat

from typing import Dict, List, Optional, Tuple
from .base import FieldBase
from .exceptions import InvalidFieldDataError, InvalidStatusTransitionError
from .repository import FieldRepository

class FieldService:
    GEÇERLİ_GEÇİŞLER: Dict[str, set[str]] = {
        "empty": {"planted"},
        "planted": {"growing", "empty"},
        "growing": {"harvest_ready", "planted"},
        "harvest_ready": {"empty"},
    }

    def __init__(self, repository: FieldRepository) -> None:
        self._repository = repository

    def yeni_parsel_ekle(self, parsel: FieldBase) -> FieldBase:
        pass

    def parsel_sil(self, field_id: str) -> FieldBase:
        pass

    def urun_ek(self, field_id: str, crop_name: str) -> FieldBase:
        pass

    def durum_guncelle(self, field_id: str, yeni_durum: str) -> FieldBase:
        pass

    def urune_gore_listele(self, crop_name: str) -> List[FieldBase]:
        pass

    def toplam_ekili_alan_hesapla(self) -> float:
        pass

    def toplam_tüm_alan_hesapla(self) -> float:
        pass

    def hasada_hazir_parselleri_listele(self) -> List[FieldBase]:
        pass

    def toprak_turune_gore_toplam_alan(self, soil_type: str) -> float:
        pass

    def toplam_tahmini_rekolte_hesapla(self) -> float:
        pass

    def gunluk_toplam_su_ihtiyaci(self) -> float:
        pass

    def parsel_ozet_raporu_olustur((self)) -> List[str]:
        # Çok biçimlilik (polymorphism) örneği
        pass

    def parsel_alanlarini_sirala(self, azalan: bool = True) -> List[FieldBase]:
        pass