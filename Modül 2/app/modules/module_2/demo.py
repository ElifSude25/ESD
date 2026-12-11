# Modulu bagimsiz olarak test etmek ve ornek ciktilari gormek icin senaryo dosyasi
from datetime import date
from app.modules.module_2.implementations import (
    DripIrrigation,
    FloodIrrigation,
    IrrigationPlanBase,
    SprinklerIrrigation,
)
from app.modules.module_2.repository import IrrigationPlanRepository

def modulu_calistir():
    #sulama modulunu tek basina calistiran ornek senaryo.
    depo = IrrigationPlanRepository()

    plan1 = DripIrrigation("P-101", "TARLA-1", 1200, date(2026, 6, 10), 40)
    plan2 = SprinklerIrrigation("P-102", "TARLA-2", 2500, date(2026, 6, 12), 15)
    plan3 = FloodIrrigation("P-103", "TARLA-1", 4000, date(2026, 6, 15), 20)
    plan4 = DripIrrigation.yedekplan("P-104", "TARLA-3")

    for plan in (plan1, plan2, plan3):
        depo.plan_ekle(plan)
        print(plan.plan_tanimla())
        print("  Tuketim (L):", plan.su_tuketimini_hesapla())
        print("  Tuketim (m3):", IrrigationPlanBase.litreden_metrekupe(plan.su_tuketimini_hesapla()))

    print("\n--- Durum Gecisleri ---")
    plan1.baslama_plani()
    plan1.bitirme_plani()
    print("Plan 1 yeni durum:", plan1.status)

    print("\n--- Salma Sulama Kontrolleri ---")
    print(plan3.yagmurlu_gun_sulama_yapma("P-103", False))
    print("Sulama araligi (gun):", plan3.sulama_araligi_hesapla(5))
    print(plan3.parsele_gore_listele("TARLA-1", 10, 2, sira_geldi_mi=True))
    print(plan3.aylik_su_tuketim_raporu(6))

    print("\n--- Depo Sorgulari ---")
    bulunan = depo.id_ile_bulma("P-102")
    print("ID ile bulunan:", bulunan.plan_tanimla() if bulunan else None)
    print("TARLA-1 plan sayisi:", len(depo.parsele_gore_filtreleme("TARLA-1")))
    tarih_filtre = depo.tarihe_gore_filtrele(date(2026, 6, 1), date(2026, 6, 13))
    print("Tarih araligindaki plan sayisi:", len(tarih_filtre))

    silindi_mi = depo.plan_sil("P-102")
    print("P-102 silindi mi?:", silindi_mi, "| Kalan plan:", len(depo.planlar))
    print("Yedek plan tanimi:", plan4.plan_tanimla())

    print("\n--- Yeni Sulama ve Maliyet Kontrolleri ---")
    print("Plan 1 ozeti:", plan1.plan_ozeti())
    print("Plan 1 saatlik debi (L/saat):", plan1.damla_debisi_saatlik(4))
    print("Plan 1 uygun damla araligi (cm):", plan1.uygun_damla_araligi_cm("domates"))
    print("Plan 1 tahmini maliyet:", plan1.tahmini_su_maliyeti(2))

    print("Plan 2 ruzgar uyarisi:", plan2.ruzgar_kaybi_uyarisi(18))
    print("Plan 2 basinc durumu:", plan2.basinc_durumu(3))

    print("Plan 3 emilim suresi (saat):", plan3.tahmini_toprak_emilim_suresi_saat(500))
    print("Plan 3 sulama suresi (dk):", plan3.tahmini_sulama_suresi_dakika(100))

    print("\n--- Yeni Depo Raporlari ---")
    print("Aktif/planli plan sayisi:", len(depo.aktif_veya_planli_planlar()))
    print("Depo toplam tuketim (L):", depo.toplam_tuketim())
    print("TARLA-1 toplam tuketim (L):", depo.parsele_gore_toplam_tuketim("TARLA-1"))
    print("Kalan depo kapasitesi (L):", depo.kalan_depo_kapasitesi_litre())
    print("Plan baslatma kontrolu:", depo.plan_baslatmayi_kontrol_et("P-103"))

    print("\n--- Yeni Metotlar Kontrolu ---")
    print("Plan 1 gecis (running):", plan1.durum_gecis_gecerli_mi("running"))
    print("Plan 1 bilgi sozlugu:", plan1.plan_bilgi_sozlugu())
    print("Plan 1 gunluk damla ihtiyaci (5 gun):", plan1.gunluk_damla_ihtiyaci(5))
    print("Plan 2 kaplama alani (hektar):", plan2.kaplama_alani_hektar(12, 10))
    print("Plan 3 egim ayarli tuketim (%10):", plan3.egim_ve_kayip_ayarli_tuketim(10))
    print("Depo durum ozeti:", depo.durum_ozeti_sayilari())
    en_yuksek = depo.en_yuksek_tuketimli_plan()
    print("En yuksek tuketimli plan:", en_yuksek.plan_id if en_yuksek else None)
    print(depo.plani_duruma_gore_guncelle("P-101", "running"))

    print("\n--- Ek Metot ve Depo Sorgulari ---")
    
    ref_tarih = date(2026, 12, 15)
    print("Plan 1 gecikmeli mi:", plan1.gecikmeli_mi(ref_tarih))
    print("Plan 1 vs Plan 3:", plan1.plan_karsilastir_metni(plan3))
    print("Plan 1 hat sayisi tahmini:", plan1.hat_sayisi_tahmini(200, 0.5))
    print("Plan 2 buharlasma kaybi (32C):", plan2.buharlasma_kaybi_tahmini(32))
    print("Plan 3 tava bolgesi ihtiyaci (6 tava):", plan3.tava_bolgesi_ihtiyaci(6))
    print("Damla plan sayisi:", len(depo.turu_ne_olan_planlar(DripIrrigation)))
    print("Toplam tahmini maliyet (0.05/L):", depo.toplam_maliyet_tahmini(0.05))
    print("Gecikmis plan sayisi:", len(depo.gecikmis_planlar(ref_tarih)))

    print("\n--- Ek Rapor ve Kayip Kontrolleri ---")
    print("Plan 1 ozet:", plan1.ozet_satiri())
    print("Plan 1 kalan gun:", plan1.kalan_gun_sayisi(ref_tarih))
    print("Plan 1 saatlik debi (3s):", plan1.damlatma_debisi_saatlik(3))
    print("Plan 2 ruzgar kaybi (18 km/h):", plan2.ruzgar_kaybi_tahmini(18))
    print("Plan 3 sizma kaybi (%10):", plan3.sizma_kaybi_litresi(0.10))
    print("Ortalama tuketim (L):", depo.ortalama_tuketim_litre())
    print("Planned sayisi:", len(depo.duruma_gore_planlar("planned")))
    for satir in depo.ozet_raporu_listesi():
        print(" ", satir)

    print("\n--- Yeni Operasyonel ve Depo Islemleri ---")
    print("Plan 1 saat 8 uygun mu:", plan1.sulama_saati_uygun_mu(8))
    print("Plan 1 gubre dozu (25 ml/100L):", plan1.gubre_enjeksiyon_ml(25))
    print("Plan 2 atis yaricapi (3 bar):", plan2.atis_yaricapi_metre(3))
    print("Plan 3 emilim suresi (40 L/dk):", plan3.tahmini_emilim_dakika(40))
    print("Planned toplam litre:", depo.duruma_gore_toplam_litre("planned"))
    print("Tarihteki plan sayisi:", len(depo.tarihteki_planlar(plan1.schedule_date)))
    print("Plan 1 2 gun ertelendi mi:", plan1.plan_tarihini_ertele(2))

    print("\n--- Yeni Operasyonel ve Depo Islemleri ---")
    print("Plan 1 saat 8 uygun mu:", plan1.sulama_saati_uygun_mu(8))
    print("Plan 1 gubre dozu (25 ml/100L):", plan1.gubre_enjeksiyon_ml(25))
    print("Plan 2 atis yaricapi (3 bar):", plan2.atis_yaricapi_metre(3))
    print("Plan 3 emilim suresi (40 L/dk):", plan3.tahmini_emilim_dakika(40))
    print("Planned toplam litre:", depo.duruma_gore_toplam_litre("planned"))
    print("Tarihteki plan sayisi:", len(depo.tarihteki_planlar(plan1.schedule_date)))
    print("Plan 1 2 gun ertelendi mi:", plan1.plan_tarihini_ertele(2))

    print("\n--- Depo Genel Istatistik Ozeti ---")
    istatistik = depo.genel_istatistik_ozeti(ref_tarih)
    for anahtar, deger in istatistik.items():
        print(f"  {anahtar}: {deger}")

if __name__ == "__main__":
    modulu_calistir()



    
