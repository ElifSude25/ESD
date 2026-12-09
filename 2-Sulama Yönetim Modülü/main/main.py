from datetime import date
from app.modules.module_2.implementations import (
    DripIrrigation,
    FloodIrrigation,
    IrrigationPlanBase,
    SprinklerIrrigation,
)
from app.modules.module_2.repository import IrrigationPlanRepository

def entegrasyon_senaryosu_calistir():
    depo = IrrigationPlanRepository()

    planlar = [
        DripIrrigation("PLN-01", "PARSEL-A", 1500, date(2026, 7, 1), 50),
        SprinklerIrrigation("PLN-02", "PARSEL-B", 2800, date(2026, 7, 2), 18),
        FloodIrrigation("PLN-03", "PARSEL-A", 4500, date(2026, 7, 3), 25),
    ]

    for plan in planlar:
        depo.plan_ekle(plan)

    # Plan baslatma ve tamamlanma ornegi
    planlar[0].baslama_plani()
    planlar[0].bitirme_plani()

    # Parsel bazli toplam tuketim hesabi
    parsel_a_planlari = depo.parsele_gore_filtreleme("PARSEL-A")
    toplam_litre = sum(p.su_tuketimini_hesapla() for p in parsel_a_planlari)
    toplam_m3 = IrrigationPlanBase.litreden_metrekupe(toplam_litre)

    print("PARSEL-A plan sayisi:", len(parsel_a_planlari))
    print("PARSEL-A toplam su tuketimi (L):", toplam_litre)
    print("PARSEL-A toplam su tuketimi (m3):", toplam_m3)
    print(planlar[2].aylik_su_tuketim_raporu(7))

    print("\n--- Entegrasyon Ek Kontrolleri ---")
    print(planlar[0].plan_ozeti())
    print("PLN-01 saatlik debi (L/saat):", planlar[0].damla_debisi_saatlik(5))
    print("PLN-01 damla araligi (cm):", planlar[0].uygun_damla_araligi_cm("biber"))
    print("PLN-01 tahmini maliyet:", planlar[0].tahmini_su_maliyeti(3))

    print("PLN-02 ruzgar uyarisi:", planlar[1].ruzgar_kaybi_uyarisi(28))
    print("PLN-02 basinc durumu:", planlar[1].basinc_durumu(2))

    print("PLN-03 emilim suresi (saat):", planlar[2].tahmini_toprak_emilim_suresi_saat(600))
    print("PLN-03 sulama suresi (dk):", planlar[2].tahmini_sulama_suresi_dakika(120))

    print("Aktif/planli plan sayisi:", len(depo.aktif_veya_planli_planlar()))
    print("Depo toplam tuketim (L):", depo.toplam_tuketim())
    print("PARSEL-A toplam tuketim (L):", depo.parsele_gore_toplam_tuketim("PARSEL-A"))
    print("Kalan depo kapasitesi (L):", depo.kalan_depo_kapasitesi_litre())
    print("PLN-03 baslatma kontrolu:", depo.plan_baslatmayi_kontrol_et("PLN-03"))

    print("\n--- Entegrasyon Yeni Metot Kontrolleri ---")
    print("PLN-01 gecis (running):", planlar[0].durum_gecis_gecerli_mi("running"))
    print("PLN-01 bilgi sozlugu:", planlar[0].plan_bilgi_sozlugu())
    print("PLN-01 gunluk damla (4 gun):", planlar[0].gunluk_damla_ihtiyaci(4))
    print("PLN-02 kaplama alani (hektar):", planlar[1].kaplama_alani_hektar(8, 12))
    print("PLN-03 egim ayarli tuketim (%15):", planlar[2].egim_ve_kayip_ayarli_tuketim(15))
    print("Depo durum sayilari:", depo.durum_ozeti_sayilari())
    max_plan = depo.en_yuksek_tuketimli_plan()
    print("En yuksek plan:", max_plan.plan_id if max_plan else None)
    print(depo.plani_duruma_gore_guncelle("PLN-02", "running"))

    print("\n--- Entegrasyon Ek Sorgu ve Maliyet Kontrolleri ---")
    
    kontrol_tarihi = date(2026, 12, 15)
    print("PLN-01 gecikmeli mi:", planlar[0].gecikmeli_mi(kontrol_tarihi))
    print("PLN-01 vs PLN-03:", planlar[0].plan_karsilastir_metni(planlar[2]))
    print("PLN-01 hat sayisi tahmini:", planlar[0].hat_sayisi_tahmini(150, 0.5))
    print("PLN-02 buharlasma kaybi (28C):", planlar[1].buharlasma_kaybi_tahmini(28))
    print("PLN-03 tava bolgesi ihtiyaci (4 tava):", planlar[2].tava_bolgesi_ihtiyaci(4))
    print("Yagmurlama plan sayisi:", len(depo.turu_ne_olan_planlar(SprinklerIrrigation)))
    print("Toplam tahmini maliyet (0.04/L):", depo.toplam_maliyet_tahmini(0.04))
    print("Gecikmis planlar:", [p.plan_id for p in depo.gecikmis_planlar(kontrol_tarihi)])

    print("\n--- Entegrasyon Ek Rapor Kontrolleri ---")
    print("PLN-01 ozet:", planlar[0].ozet_satiri())
    print("PLN-01 kalan gun:", planlar[0].kalan_gun_sayisi(kontrol_tarihi))
    print("PLN-01 saatlik debi (2s):", planlar[0].damlatma_debisi_saatlik(2))
    print("PLN-02 ruzgar kaybi (22 km/h):", planlar[1].ruzgar_kaybi_tahmini(22))
    print("PLN-03 sizma kaybi (%12):", planlar[2].sizma_kaybi_litresi(0.12))
    print("Depo ortalama tuketim:", depo.ortalama_tuketim_litre())
    print("Depo ozet satir sayisi:", len(depo.ozet_raporu_listesi()))

    print("\n--- Entegrasyon Operasyonel Kontrolleri ---")
    print("PLN-01 saat 14 uygun mu:", planlar[0].sulama_saati_uygun_mu(14))
    print("PLN-01 gubre dozu (20 ml/100L):", planlar[0].gubre_enjeksiyon_ml(20))
    print("PLN-02 atis yaricapi (2.5 bar):", planlar[1].atis_yaricapi_metre(2.5))
    print("PLN-03 emilim suresi (50 L/dk):", planlar[2].tahmini_emilim_dakika(50))
    print("Planned toplam litre:", depo.duruma_gore_toplam_litre("planned"))
    print("Tarihteki planlar:", [p.plan_id for p in depo.tarihteki_planlar(planlar[0].schedule_date)])

def main():
    #moduler arasi entegrasyon senaryosu.
    entegrasyon_senaryosu_calistir()

if __name__ == "__main__":
    main()



    