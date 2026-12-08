from datetime import date, timedelta
from .repository import FieldRepository
from .service import FieldService, FieldReportService,FieldOccupiedError,FieldError

# Dışarıdan verilen örnek veriler (sınıfların içine gömülmez); P-005 ve P-006 bilerek hatalıdır
PARSEL_VERILERI = [
    {"type": "grain", "field_id": "P-001", "name": "Kuzey Tarla", "area_decare": 120, "soil_type": "loam", "grain_type": "buğday"},
    {"type": "vegetable", "field_id": "P-002", "name": "Dere Kenarı", "area_decare": 15.5, "soil_type": "silt", "irrigation_frequency": 4},
    {"type": "orchard", "field_id": "P-003", "name": "Elma Bahçesi", "area_decare": 40, "soil_type": "clay", "tree_count": 300},
    {"type": "grain", "field_id": "P-004", "name": " Güney Tarla ", "area_decare": 80, "soil_type": "sandy", "grain_type": "arpa"},
    {"type": "vegetable", "field_id": "P-005", "name": "Sera Önü", "area_decare": -5, "soil_type": "loam", "irrigation_frequency": 3},
    {"type": "orchard", "field_id": "P-006", "name": "Kayısılık", "area_decare": 25, "soil_type": "mars", "tree_count": 120},
]

# Repository ve servisleri kurar, verileri ekler, hatalıları yazdırır; (repo, servis, rapor) döndürür
def kurulum():
    repo=FieldRepository()
    servis,hatalar=FieldService.from_data(repo,PARSEL_VERILERI)
    if hatalar:
        for veri,mesaj in hatalar:
            print(veri.get("field_id"),"=",mesaj)
    rapor=FieldReportService(repo)
    return repo,servis,rapor

# P-001, P-002, P-003'e ürün eker; geçersiz işlemleri try/except ile gösterir (dolu parsele ekim, atlayan durum geçişi)
def ekim_ve_durum(servis):
    servis.plant_crop("P-001","buğday")
    servis.plant_crop("P-002","barbunya")
    servis.plant_crop("P-003","böğürtlen")
    try:
        servis.plant_crop("P-001", "barbunya")
    except FieldOccupiedError as hata:
        print(hata)
    try:
        servis.update_status("P-004", "harvest_ready")
    except FieldError as hata:
        print(hata)

# Ekim tarihlerini geriye çekip update_statuses_by_date ile ilerletir; hasada hazır olanı harvest_field ile boşaltır
def hasat_ve_rapor(repo,servis,rapor):
    parsel=repo.get_by_id("P-001")
    parsel._planted_on=date.today()-timedelta(days=140)
    servis.update_statuses_by_date(date.today())
    hazir=servis.list_harvest_ready()
    if hazir:
        hasat=servis.harvest_field(hazir[0].field_id)
        print("Hasat edildi:",hasat)
    print(rapor.generate_report())

# Tüm parselleri aynı döngüde gezip verim/su/süre yazdırır (çok biçimlilik gösterisi)
def cok_bicimlilik(repo):
    for parsel in repo.get_all():
        print(parsel.field_id,
              "verim:",parsel.estimated_yield_kg(),
              "su:",parsel.weekly_water_need_liters(),
              "süre:",parsel.growth_days())

# Tüm adımları sırayla çalıştırır ve repository'yi JSON'a kaydeder
def main():
    repo,servis,rapor=kurulum()
    ekim_ve_durum(servis)
    hasat_ve_rapor(repo,servis,rapor)
    cok_bicimlilik(repo)
    repo.save_to_json("parseller.json")
    print("Kayıt tamamlandı: parseller.json")

if __name__=="__main__":
    main()