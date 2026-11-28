# Bellek içi kayıt ekleme/silme/arama/filtreleme

from typing import Dict, List, Optional
from .base import FieldBase
from .exceptions import DuplicateFieldError, FieldNotFoundError

class FieldRepository:
    def __init__(self) -> None:
        self._fields: Dict[str, FieldBase] = {}

    def ekle(self, parsel: FieldBase) -> None:
        pass

    def sil(self, field_id: str) -> FieldBase:
        pass

    def id_ile_bul(self, field_id: str) -> FieldBase:
        pass

    def tumunu_listele(self) -> List[FieldBase]:
        pass

    def duruma_gore_filtrele(self, status: str) -> List[FieldBase]:
        pass

    def toprak_turune_gore_filtrele(self, soil_type: str) -> List[FieldBase]:
        pass

    def urun_ismine_gore_filtrele(self, crop_name: str) -> List[FieldBase]:
        pass

    def parsel_tipine_gore_filtrele(self, field_type: type) -> List[FieldBase]:
        pass

    def var_mi(self, field_id: str) -> bool:
        pass

    def toplam_parsel_sayisi(self) -> int:
        pass

    def temizle(self) -> None:
        pass