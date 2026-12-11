import importlib.util
import sys
from datetime import date
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
MODUL_1_DIR = ROOT_DIR / "Modül 1"
MODUL_2_DIR = ROOT_DIR / "Modül 2"
MODUL_3_DIR = ROOT_DIR / "Modül 3"

for yol in (MODUL_1_DIR, MODUL_2_DIR, MODUL_3_DIR):
    if str(yol) not in sys.path:
        sys.path.insert(0, str(yol))

def _dosyadan_yukle(modul_adi, dosya_yolu):
    spec = importlib.util.spec_from_file_location(modul_adi, dosya_yolu)
    if spec is None or spec.loader is None:
        raise ImportError(f"Modül yüklenemedi: {dosya_yolu}")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul

# 1. Parsel Yönetim Modülü (Modül 1/main.py)
parsel_main = _dosyadan_yukle("parsel_main", MODUL_1_DIR / "main.py")

# 2. Sulama Yönetim Modülü (Modül 2/main/main.py)
sulama_main = _dosyadan_yukle("sulama_main", MODUL_2_DIR / "main" / "main.py")

# 3. Hasat & Depo Modülü (Modül 3/main.py)
hasat_main = _dosyadan_yukle("hasat_main", MODUL_3_DIR / "main.py")

from app.modules.module_2.implementations import (
    DripIrrigation,
    FloodIrrigation,
    IrrigationPlanBase,
    SprinklerIrrigation,
)
from app.modules.module_2.repository import IrrigationPlanRepository

def sulama_entegrasyonu(parsel_servis):
    print("\n=== 2. SULAMA YÖNETİM MODÜLÜ ENTEGRASYONU ===")
    sulama_deposu = IrrigationPlanRepository()

    planlar = [
        DripIrrigation("PLN-01", "P-002", 1500, date.today(), 50),
        SprinklerIrrigation("PLN-02", "P-003", 2800, date.today(), 18),
        FloodIrrigation("PLN-03", "P-003", 4500, date.today(), 25),
    ]

    for plan in planlar:
        parsel = parsel_servis.ensure_irrigable(plan.field_id)
        sulama_deposu.plan_ekle(plan)
        print(f"Plan eklendi -> {plan.plan_id} | Parsel: {parsel.name} ({parsel.field_id})")

    planlar[0].baslama_plani()
    planlar[0].bitirme_plani()
    toplam_l = sulama_deposu.toplam_tuketim()
    print(f"Toplam sulama tüketimi: {toplam_l} L ({IrrigationPlanBase.litreden_metrekupe(toplam_l)} m3)")

    print("\n--- Sulama Modülü Kendi Ana Senaryosu ---")
    sulama_main.main()
    return sulama_deposu

def hasat_entegrasyonu(parsel_servis):
    print("\n=== 3. HASAT & DEPO MODÜLÜ ENTEGRASYONU ===")
    parsel_servis.update_status("P-002", "growing")
    parsel_servis.update_status("P-002", "harvest_ready")
    hasat_ozeti = parsel_servis.harvest_field("P-002")
    print("Parsel modülünden hasat sonucu:", hasat_ozeti)
    return hasat_main.main()

def main():
    print("=== 1. PARSEL YÖNETİM MODÜLÜ ENTEGRASYONU ===")
    repo, servis, rapor = parsel_main.parsel_olustur_ve_ek()
    parsel_main.sulama_kapisini_dene(servis)

    sulama_entegrasyonu(servis)
    hasat_entegrasyonu(servis)

    print("\n=== GÜNCEL PARSEL RAPORU ===")
    print(rapor.generate_report())

if __name__ == "__main__":
    main()