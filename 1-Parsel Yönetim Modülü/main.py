from datetime import date, timedelta
from modüller.modül1 import FieldRepository, FieldService, FieldReportService
from modüller.modül1.demo import PARSEL_VERILERI

# Entegrasyon adım 1 (field): parseller oluşturulur ve ürün ekilir; (repo, servis, rapor) döndürür
def parsel_olustur_ve_ek():
    repo=FieldRepository()
    servis,hatalar=FieldService.from_data(repo,PARSEL_VERILERI)
    rapor=FieldReportService(repo)
    
    return repo,servis,rapor

# Entegrasyon adım 2 (irrigation -> field): sulama modülünün kullanacağı ensure_irrigable kapısını boş ve ekili parselde dener
def sulama_kapisini_dene(servis): pass


# Entegrasyon adım 3 (harvest -> field): hasada hazır parsel harvest_field ile boşaltılır, sonuç sözlüğü yazdırılır
def hasat_kapisini_dene(servis): pass


# Senaryoyu sırayla çalıştırır ve parsel raporunu yazdırır
def main(): pass


if __name__ == "__main__":
    main()