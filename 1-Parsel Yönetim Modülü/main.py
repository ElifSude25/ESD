from datetime import date, timedelta
from modüller.modül1 import FieldRepository, FieldService, FieldReportService,FieldEmptyError
from modüller.modül1.demo import PARSEL_VERILERI

# Entegrasyon adım 1 (field): parseller oluşturulur ve ürün ekilir; (repo, servis, rapor) döndürür
def parsel_olustur_ve_ek():
    repo=FieldRepository()
    servis,hatalar=FieldService.from_data(repo,PARSEL_VERILERI)
    for veri,mesaj in hatalar:
        print("Eklenemedi:",veri.get("field_id"),"-",mesaj)
    servis.plant_crop("P-002","barbunya")
    servis.plant_crop("P-003","böğürtlen")
    rapor=FieldReportService(repo)
    return repo,servis,rapor

# Entegrasyon adım 2 (irrigation -> field): sulama modülünün kullanacağı ensure_irrigable kapısını boş ve ekili parselde dener
def sulama_kapisini_dene(servis):
    try:
        servis.ensure_irrigable("P-001")
    except FieldEmptyError as hata:
        print("Boş parseli sulama hatası:",hata)
    sulanan=servis.ensure_irrigable("P-002")
    print("Sulanabiilir parsel:",sulanan)

# Entegrasyon adım 3 (harvest -> field): hasada hazır parsel harvest_field ile boşaltılır, sonuç sözlüğü yazdırılır
def hasat_kapisini_dene(servis):
    servis.update_status("P-002","growing")
    servis.update_status("P-002","harvest_ready")
    sonuc=servis.harvest_field("P-002")
    print("Hasat sonucu:",sonuc)

# Senaryoyu sırayla çalıştırır ve parsel raporunu yazdırır
def main():
    repo,servis,rapor=parsel_olustur_ve_ek()
    sulama_kapisini_dene(servis)
    hasat_kapisini_dene(servis)
    print(rapor.generate_report())

if __name__ == "__main__":
    main()