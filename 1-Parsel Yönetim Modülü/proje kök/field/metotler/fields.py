# GrainField, VegetableField, OrchardField

from typing import Any, Dict, Optional
from .base import FieldBase
from .exceptions import InvalidFieldDataError

class GrainField(FieldBase):
    def __init__(
        self,
        field_id: str,
        name: str,
        area_decare: float,
        soil_type: str,
        grain_type: str,
        crop_name: Optional[str] = None,
        status: str = "empty",
    ) -> None:
        # super().__init__ çağrısı ve grain_type doğrulaması
        pass

    @property
    def grain_type(self) -> str:
        pass

    @grain_type.setter
    def grain_type(self, value: str) -> None:
        pass

    def tahmini_verim_kg(self) -> float:
        pass

    def bakim_ozeti(self) -> str:
        pass

    def su_ihtiyaci_litre(self) -> float:
        pass

    def detayli_bilgi(self) -> Dict[str, Any]:
        pass

    def __str__(self) -> str:
        pass


class VegetableField(FieldBase):
    def __init__(
        self,
        field_id: str,
        name: str,
        area_decare: float,
        soil_type: str,
        irrigation_frequency_days: int,
        crop_name: Optional[str] = None,
        status: str = "empty",
    ) -> None:
        # super().__init__ ve irrigation_frequency_days doğrulaması
        pass

    @property
    def irrigation_frequency_days(self) -> int:
        pass

    @irrigation_frequency_days.setter
    def irrigation_frequency_days(self, value: int) -> None:
        pass

    def tahmini_verim_kg(self) -> float:
        pass

    def bakim_ozeti(self) -> str:
        pass

    def su_ihtiyaci_litre(self) -> float:
        pass

    def detayli_bilgi(self) -> Dict[str, Any]:
        pass

    def __str__(self) -> str:
        pass


class OrchardField(FieldBase):
    def __init__(
        self,
        field_id: str,
        name: str,
        area_decare: float,
        soil_type: str,
        tree_count: int,
        crop_name: Optional[str] = None,
        status: str = "empty",
    ) -> None:
        # super().__init__ ve tree_count doğrulaması (>=0)
        pass

    @property
    def tree_count(self) -> int:
        pass

    @tree_count.setter
    def tree_count(self, value: int) -> None:
        pass

    def tahmini_verim_kg(self) -> float:
        pass

    def bakim_ozeti(self) -> str:
        pass

    def su_ihtiyaci_litre(self) -> float:
        pass

    def detayli_bilgi(self) -> Dict[str, Any]:
        pass

    def __str__(self) -> str:
        pass