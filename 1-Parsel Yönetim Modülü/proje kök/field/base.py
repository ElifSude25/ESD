# FieldBase (ABC, @property/@setter, sınıf/statik

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from .exceptions import InvalidFieldDataError

class FieldBase(ABC):
    VALID_STATUSES: tuple[str, ...] = ("empty", "planted", "growing", "harvest_ready")
    SQUARE_METERS_PER_DECARE: float = 1000.0
    olusturulan_parsel_sayisi: int = 0

    def __init__(
        self,
        field_id: str,
        name: str,
        area_decare: float,
        soil_type: str,
        crop_name: Optional[str] = None,
        status: str = "empty",
    ) -> None:
        # Doğrulamaları yap ve öznitelikleri atamalı
        pass

    @property
    def field_id(self) -> str:
        pass

    @property
    def name(self) -> str:
        pass

    @name.setter
    def name(self, value: str) -> None:
        pass

    @property
    def area_decare(self) -> float:
        pass

    @area_decare.setter
    def area_decare(self, value: float) -> None:
        # Alanın > 0 kontrolü
        pass

    @property
    def soil_type(self) -> str:
        pass

    @soil_type.setter
    def soil_type(self, value: str) -> None:
        pass

    @property
    def crop_name(self) -> Optional[str]:
        pass

    @crop_name.setter
    def crop_name(self, value: Optional[str]) -> None:
        pass

    @property
    def status(self) -> str:
        pass

    @status.setter
    def status(self, value: str) -> None:
        # Durumun VALID_STATUSES içinde olması kontrolü
        pass

    @staticmethod
    def gecerli_durum_mu(status: str) -> bool:
        pass

    @staticmethod
    def dekar_metrekareye_cevir(dekar: float) -> float:
        pass

    @classmethod
    def sozlukten_urete(cls, veri: Dict[str, Any]) -> "FieldBase":
        pass

    @abstractmethod
    def tahmini_verim_kg(self) -> float:
        """Parsel türüne göre tahmini rekolteyi hesaplar."""
        pass

    @abstractmethod
    def bakim_ozeti(self) -> str:
        """Parsel türüne özgü bakım planı ve özetini döndürür."""
        pass

    @abstractmethod
    def su_ihtiyaci_litre(self) -> float:
        """Parselin günlük/haftalık su ihtiyacını hesaplar."""
        pass

    def detayli_bilgi(self) -> Dict[str, Any]:
        pass

    def __str__(self) -> str:
        pass

    def __repr__(self) -> str:
        pass

    def __eq__(self, other: object) -> bool:
        pass

    def __lt__(self, other: "FieldBase") -> bool:
        pass