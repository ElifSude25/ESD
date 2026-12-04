import modüller.modül1.base as b
import modüller.modül1.fields as f

print("base dosyası:", b.__file__)
print("fields dosyası:", f.__file__)
print("estimated_yield_kg kaynak kodu:\n", __import__("inspect").getsource(f.OrchardField.estimated_yield_kg))
print("FieldBase.__init__ kaynak kodu:\n", __import__("inspect").getsource(b.FieldBase.__init__))
import sys
from pathlib import Path

# Modül kökünü (1-Parsel Yönetim Modülü) sys.path'e ekle
MODUL_KOK = Path(__file__).resolve().parent
if str(MODUL_KOK) not in sys.path:
    sys.path.insert(0, str(MODUL_KOK))

from modüller.modül1.base import FieldBase, FieldStatus, SoilType
from modüller.modül1.exceptions import (
    FieldEmptyError,
    FieldOccupiedError,
    InvalidFieldDataError,
    InvalidStatusTransitionError,
)
from modüller.modül1.fields import GrainField, OrchardField, VegetableField


def hatali_bekle(istisna_sinifi, islem, aciklama):
    try:
        islem()
    except istisna_sinifi as hata:
        print(f"[OK - Beklenen Hata] {aciklama}: {hata}")
    except Exception as baska_hata:
        print(f"[FARKLI HATA] {aciklama}: {type(baska_hata).__name__} -> {baska_hata}")
    else:
        print(f"[EKSİK HATA] {aciklama}: Hata fırlatılmadı!")


def calistir():
    FieldBase.reset_counter()

    tahil = GrainField("T-1", "Kuzey Tahıl", 50, "loam", "Buğday")
    sebze = VegetableField("S-1", "Güney Sebze", 20, "silt", 3)
    meyve = OrchardField("M-1", "Doğu Meyve", 40, "clay", 300)

    print("Oluşturulan parsel sayısı:", FieldBase.get_total_created())
    print("Boşken tahmini verim (meyve):", meyve.estimated_yield_kg())
    print("Boşken haftalık su (meyve):", meyve.weekly_water_need_liters())

    # Yaşam döngüsü: empty -> planted -> growing -> harvest_ready -> empty
    meyve.plant("Elma", "2026-03-01")
    print("Ekildikten sonra:", meyve.describe())
    print("Verim / Su / Gün / Ek bilgi:", meyve.estimated_yield_kg(), meyve.weekly_water_need_liters(), meyve.growth_days(), meyve.extra_info())
    print("Dönüm başı ağaç:", meyve.trees_per_decare())
    print("Ağaç ekleme (+50):", meyve.add_trees(50))
    meyve.remove_trees(100)
    print("Ağaç çıkarma (-100) -> Güncel sayı:", meyve.tree_count)
    print("3 günlük su ihtiyacı:", meyve.water_need_for(3))
    print("Geçen gün (2026-03-11):", meyve.days_since_planting("2026-03-11"))

    meyve.start_growing()
    meyve.mark_harvest_ready()
    hasat_edilen = meyve.harvest()
    print("Hasat edilen ürün:", hasat_edilen, "| Yeni durum:", meyve.status.value, "| Boş mu?:", meyve.is_empty())
    print("Geçmiş:", meyve.history)

    # Tahıl ve sebze kontrolleri
    tahil.plant("Buğday")
    print("Tohum ihtiyacı (tahıl):", tahil.seed_needed_kg(), "| Kışlık mı?:", tahil.is_winter_grain())

    sebze.plant("Domates")
    print("Yoğun bakım mı? (sebze):", sebze.is_high_maintenance(), "| Sulama aralığı (gün):", sebze.next_irrigation_gap_days())

    # Hata senaryoları
    hatali_bekle(FieldOccupiedError, lambda: tahil.plant("Arpa"), "Dolu parsele ekim")
    hatali_bekle(InvalidStatusTransitionError, lambda: tahil.harvest(), "Hasada hazır olmayan parseli hasat")
    hatali_bekle(FieldEmptyError, lambda: meyve.days_since_planting(), "Boş parselde ekim günü")
    hatali_bekle(InvalidFieldDataError, lambda: OrchardField("M-2", "Hatalı", 10, "loam", 0), "Ağaç sayısı 0")
    hatali_bekle(InvalidFieldDataError, lambda: OrchardField("M-2", "Hatalı", 10, "loam", True), "Ağaç sayısı bool (True)")
    hatali_bekle(InvalidFieldDataError, lambda: meyve.add_trees(True), "add_trees bool")
    hatali_bekle(InvalidFieldDataError, lambda: meyve.remove_trees(500), "Tüm/fazla ağaç silme")
    hatali_bekle(InvalidFieldDataError, lambda: meyve.water_need_for(False), "water_need_for bool")

    # Sözlük dönüşümü (to_dict / from_dict)
    sozluk = meyve.to_dict()
    print("to_dict:", sozluk)
    yeniden = OrchardField.from_dict(sozluk)
    print("from_dict ile üretildi:", repr(yeniden), "| Tip:", SoilType.from_text(sozluk["soil_type"]).label())


if __name__ == "__main__":
    calistir()