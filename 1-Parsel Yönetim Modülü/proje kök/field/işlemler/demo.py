# Parsel modülünün tek başına çalışan örnek senaryosu

from field.base import FieldBase
from field.fields import GrainField, VegetableField, OrchardField
from field.repository import FieldRepository
from field.service import FieldService
from field.exceptions import FieldError


def main_demo():
    print("=== PARSEL YÖNETİM MODÜLÜ DEMO KODU ===")
    
    # 1. Depo ve Servis Kurulumu
    repo = FieldRepository()
    service = FieldService(repo)

    # 2. Parsel Oluşturma Senaryoları
    # (GrainField, VegetableField, OrchardField nesneleri)

    # 3. Servis Üzerinden Ekim Yapma & Durum Güncelleme

    # 4. Filtreleme ve Raporlama (Toplam Ekili Alan, Hasada Hazır Listesi)

    # 5. Hata Yönetimi Senaryoları (Geçersiz Alan, Hatalı Durum Geçişi)


if __name__ == "__main__":
    main_demo()