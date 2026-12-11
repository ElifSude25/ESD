import unittest
from datetime import date

from app.modules.module_2.implementations import (
    DripIrrigation,
    FloodIrrigation,
    IrrigationPlanBase,
    SprinklerIrrigation,
)
from app.modules.module_2.repository import IrrigationPlanRepository

class TestIrrigationModule(unittest.TestCase):
    #sulama modulu icin birim test sinifi.

    def setUp(self):
        self.depo = IrrigationPlanRepository()
        self.damla = DripIrrigation("D-1", "F-1", 1000, date(2026, 6, 10), 20)
        self.yagmurlama = SprinklerIrrigation("S-1", "F-2", 2000, date(2026, 6, 12), 10)
        self.salma = FloodIrrigation("FL-1", "F-1", 3000, date(2026, 6, 15), 15)

    def test_plani_olusturma(self):
        self.assertEqual(self.damla.status, "planned")
        self.assertEqual(self.damla.field_id, "F-1")
        with self.assertRaises(ValueError):
            DripIrrigation("D-2", "F-1", -50, date(2026, 6, 10), 10)
        with self.assertRaises(ValueError):
            DripIrrigation("D-3", "F-1", True, date(2026, 6, 10), 10)

        sozluk = {
            "plan_id": "D-4",
            "field_id": "F-3",
            "water_liters": 500,
            "schedule_date": date(2026, 6, 20),
            "number_of_drippers":10,
        }
        nesne = DripIrrigation.sozlukten_gelen(sozluk)
        self.assertEqual(nesne.plan_id, "D-4")
        self.assertEqual(nesne.status, "planned")
        
    def test_durum_gecisi(self):
        with self.assertRaises(ValueError):
            self.damla.bitirme_plani()

        self.damla.baslama_plani()
        self.assertEqual(self.damla.status, "running")

        self.damla.bitirme_plani()
        self.assertEqual(self.damla.status, "completed")

        mesaj = self.salma.yagmurlu_gun_sulama_yapma("FL-1", True)
        self.assertEqual(self.salma.status, "skipped")
        self.assertIn("atlandi", mesaj.lower())

    def test_su_tuketim_hesaplamasi(self):
        self.assertEqual(self.damla.su_tuketimini_hesapla(), 1060)
        self.assertEqual(self.yagmurlama.su_tuketimini_hesapla(), 2050)
        self.assertEqual(self.salma.su_tuketimini_hesapla(), 3225)
        self.assertEqual(IrrigationPlanBase.litreden_metrekupe(1000), 1.0)
        self.assertAlmostEqual(self.salma.sulama_araligi_hesapla(3), 5.0)

    def test_depo_islemleri(self):
        self.depo.plan_ekle(self.damla)
        self.depo.plan_ekle(self.yagmurlama)
        self.depo.plan_ekle(self.salma)

        self.assertEqual(len(self.depo.parsele_gore_filtreleme("F-1")), 2)
        bulunan = self.depo.id_ile_bulma("S-1")
        self.assertIsNotNone(bulunan)
        self.assertEqual(bulunan.field_id, "F-2")

        tarih_sonucu = self.depo.tarihe_gore_filtrele(date(2026, 6, 10), date(2026, 6, 13))
        self.assertEqual(len(tarih_sonucu), 2)

        self.assertTrue(self.depo.plan_sil("S-1"))
        self.assertFalse(self.depo.plan_sil("S-1"))
        with self.assertRaises(TypeError):
            self.depo.plan_ekle("gecersiz_nesne")


    def test_yeni_sulama_ve_maliyet_metotlari(self):
        ozet = self.damla.plan_ozeti()
        self.assertIn("D-1", ozet)
        self.assertIn("1060", ozet)

        self.assertEqual(self.damla.tahmini_su_maliyeti(2), 2120)
        self.assertEqual(self.damla.tahmini_su_maliyeti(0), 0)
        with self.assertRaises(ValueError):
            self.damla.tahmini_su_maliyeti(-1)
        with self.assertRaises(ValueError):
            self.damla.tahmini_su_maliyeti(True)

        self.assertEqual(self.damla.damla_debisi_saatlik(4), 265.0)
        with self.assertRaises(ValueError):
            self.damla.damla_debisi_saatlik(0)

        self.assertEqual(self.damla.uygun_damla_araligi_cm("Domates"), 30)
        self.assertEqual(self.damla.uygun_damla_araligi_cm("misir"), 40)
        self.assertEqual(self.damla.uygun_damla_araligi_cm("havuc"), 25)
        with self.assertRaises(ValueError):
            self.damla.uygun_damla_araligi_cm("  ")

        self.assertIn("Yuksek ruzgar", self.yagmurlama.ruzgar_kaybi_uyarisi(30))
        self.assertIn("Orta ruzgar", self.yagmurlama.ruzgar_kaybi_uyarisi(15))
        self.assertIn("uygun", self.yagmurlama.ruzgar_kaybi_uyarisi(5).lower())
        with self.assertRaises(ValueError):
            self.yagmurlama.ruzgar_kaybi_uyarisi(-5)

        self.assertIn("Dusuk basinc", self.yagmurlama.basinc_durumu(1))
        self.assertIn("Ideal basinc", self.yagmurlama.basinc_durumu(3))
        self.assertIn("Yuksek basinc", self.yagmurlama.basinc_durumu(5))
        with self.assertRaises(ValueError):
            self.yagmurlama.basinc_durumu(0)

        self.assertEqual(self.salma.tahmini_toprak_emilim_suresi_saat(645), 5.0)
        with self.assertRaises(ValueError):
            self.salma.tahmini_toprak_emilim_suresi_saat(0)

        self.assertEqual(self.salma.tahmini_sulama_suresi_dakika(129), 25.0)
        with self.assertRaises(ValueError):
            self.salma.tahmini_sulama_suresi_dakika(-10)

    def test_yeni_depo_metotlari(self):
        self.depo.plan_ekle(self.damla)
        self.depo.plan_ekle(self.yagmurlama)
        self.depo.plan_ekle(self.salma)

        self.assertEqual(self.depo.toplam_tuketim(), 6335)
        self.assertEqual(self.depo.parsele_gore_toplam_tuketim("F-1"), 4285)
        self.assertEqual(self.depo.kalan_depo_kapasitesi_litre(), 10000)
        self.assertEqual(len(self.depo.aktif_veya_planli_planlar()), 3)

        self.yagmurlama.baslama_plani()
        self.assertEqual(len(self.depo.aktif_veya_planli_planlar()), 3)

        self.yagmurlama.bitirme_plani()
        self.assertEqual(len(self.depo.aktif_veya_planli_planlar()), 2)

        durum_filtre = self.depo.duruma_gore_filtrele("completed")
        self.assertEqual(len(durum_filtre), 1)
        self.assertEqual(durum_filtre[0].plan_id, "S-1")

        baslatma_mesaji = self.depo.plan_baslatmayi_kontrol_et("D-1")
        self.assertIn("D-1", baslatma_mesaji)

    def test_yeni_eklenen_domain_ve_depo_metotlari(self):
        self.assertTrue(self.damla.durum_gecis_gecerli_mi("running"))
        self.assertTrue(self.damla.durum_gecis_gecerli_mi("skipped"))
        self.assertFalse(self.damla.durum_gecis_gecerli_mi("completed"))
        self.assertFalse(self.damla.durum_gecis_gecerli_mi(123))

        bilgi = self.damla.plan_bilgi_sozlugu()
        self.assertEqual(bilgi["plan_id"], "D-1")
        self.assertEqual(bilgi["su_tuketimi_litre"], 1060)
        self.assertEqual(bilgi["su_tuketimi_m3"], 1.06)

        self.assertEqual(self.damla.gunluk_damla_ihtiyaci(4), 265.0)
        with self.assertRaises(ValueError):
            self.damla.gunluk_damla_ihtiyaci(0)
        with self.assertRaises(ValueError):
            self.damla.gunluk_damla_ihtiyaci(True)

        self.assertEqual(self.yagmurlama.kaplama_alani_hektar(10, 10), 0.314)
        with self.assertRaises(ValueError):
            self.yagmurlama.kaplama_alani_hektar(-2, 10)
        with self.assertRaises(ValueError):
            self.yagmurlama.kaplama_alani_hektar(10, 0)

        self.assertEqual(self.salma.egim_ve_kayip_ayarli_tuketim(0), 3225.0)
        self.assertEqual(self.salma.egim_ve_kayip_ayarli_tuketim(10), 3595.88)
        with self.assertRaises(ValueError):
            self.salma.egim_ve_kayip_ayarli_tuketim(-1)
        with self.assertRaises(ValueError):
            self.salma.egim_ve_kayip_ayarli_tuketim(60)
        with self.assertRaises(ValueError):
            self.salma.egim_ve_kayip_ayarli_tuketim(True)

        self.depo.plan_ekle(self.damla)
        self.depo.plan_ekle(self.yagmurlama)
        self.depo.plan_ekle(self.salma)

        ozet = self.depo.durum_ozeti_sayilari()
        self.assertEqual(ozet["planned"], 3)
        self.assertEqual(ozet["running"], 0)

        en_yuksek = self.depo.en_yuksek_tuketimli_plan()
        self.assertIsNotNone(en_yuksek)
        self.assertEqual(en_yuksek.plan_id, "FL-1")

        guncel_mesaj = self.depo.plani_duruma_gore_guncelle("D-1", "running")
        self.assertIn("running", guncel_mesaj)
        self.assertEqual(self.damla.status, "running")

        gecersiz_mesaj = self.depo.plani_duruma_gore_guncelle("D-1", "skipped")
        self.assertIn("gecersiz", gecersiz_mesaj.lower())

        yok_mesaj = self.depo.plani_duruma_gore_guncelle("OLMAYAN", "running")
        self.assertIn("bulunamadi", yok_mesaj.lower())

    def test_ek_domain_ve_depo_sorgu_metotlari(self):
        from datetime import date
        from app.modules.module_2.implementations import DripIrrigation, FloodIrrigation

        ileri_tarih = date(2099, 1, 1)
        gecmis_tarih = date(2000, 1, 1)

        self.assertTrue(self.damla.gecikmeli_mi(ileri_tarih))
        self.assertFalse(self.damla.gecikmeli_mi(gecmis_tarih))
        with self.assertRaises(ValueError):
            self.damla.gecikmeli_mi("2099-01-01")

        karsilastirma = self.damla.plan_karsilastir_metni(self.salma)
        self.assertIn("FL-1", karsilastirma)
        with self.assertRaises(TypeError):
            self.damla.plan_karsilastir_metni("gecersiz_plan")

        self.assertEqual(self.damla.hat_sayisi_tahmini(200, 0.5), 8)
        with self.assertRaises(ValueError):
            self.damla.hat_sayisi_tahmini(0, 0.5)
        with self.assertRaises(ValueError):
            self.damla.hat_sayisi_tahmini(200, 0)

        self.assertEqual(self.yagmurlama.buharlasma_kaybi_tahmini(20), 0.0)
        self.assertGreater(self.yagmurlama.buharlasma_kaybi_tahmini(35), 0.0)
        with self.assertRaises(ValueError):
            self.yagmurlama.buharlasma_kaybi_tahmini(True)

        self.assertEqual(self.salma.tava_bolgesi_ihtiyaci(5), 645.0)
        with self.assertRaises(ValueError):
            self.salma.tava_bolgesi_ihtiyaci(0)
        with self.assertRaises(ValueError):
            self.salma.tava_bolgesi_ihtiyaci(False)

        self.depo.plan_ekle(self.damla)
        self.depo.plan_ekle(self.yagmurlama)
        self.depo.plan_ekle(self.salma)

        damla_planlar = self.depo.turu_ne_olan_planlar(DripIrrigation)
        self.assertEqual(len(damla_planlar), 1)
        self.assertEqual(damla_planlar[0].plan_id, "D-1")
        with self.assertRaises(TypeError):
            self.depo.turu_ne_olan_planlar(FloodIrrigation.__mro__[1].__mro__[1])

        self.assertEqual(self.depo.toplam_maliyet_tahmini(0.1), 633.5)
        with self.assertRaises(ValueError):
            self.depo.toplam_maliyet_tahmini(-1)

        gecikmis = self.depo.gecikmis_planlar(ileri_tarih)
        self.assertEqual(len(gecikmis), 3)

    def test_ozet_debi_kayip_ve_rapor_metotlari(self):
        from datetime import date

        ref = date(2026, 12, 9)
        self.assertIn("D-1", self.damla.ozet_satiri())
        self.assertIsInstance(self.damla.kalan_gun_sayisi(ref), int)
        with self.assertRaises(ValueError):
            self.damla.kalan_gun_sayisi("2026-12-09")

        self.assertGreater(self.damla.damlatma_debisi_saatlik(2), 0)
        with self.assertRaises(ValueError):
            self.damla.damlatma_debisi_saatlik(0)

        self.assertEqual(self.yagmurlama.ruzgar_kaybi_tahmini(8), 0.0)
        self.assertGreater(self.yagmurlama.ruzgar_kaybi_tahmini(20), 0.0)
        with self.assertRaises(ValueError):
            self.yagmurlama.ruzgar_kaybi_tahmini(-5)

        self.assertEqual(self.salma.sizma_kaybi_litresi(0.0), 0.0)
        self.assertGreater(self.salma.sizma_kaybi_litresi(0.15), 0.0)
        with self.assertRaises(ValueError):
            self.salma.sizma_kaybi_litresi(0.9)

        self.depo.plan_ekle(self.damla)
        self.depo.plan_ekle(self.yagmurlama)
        self.depo.plan_ekle(self.salma)

        self.assertEqual(len(self.depo.duruma_gore_planlar("planned")), 3)
        self.assertGreater(self.depo.ortalama_tuketim_litre(), 0)
        self.assertEqual(len(self.depo.ozet_raporu_listesi()), 3)
        with self.assertRaises(ValueError):
            self.depo.duruma_gore_planlar("   ")

    def test_erteleme_saat_uygunluk_ve_depo_islemleri(self):
        from datetime import date

        self.assertTrue(self.damla.sulama_saati_uygun_mu(7))
        self.assertFalse(self.damla.sulama_saati_uygun_mu(14))
        with self.assertRaises(ValueError):
            self.damla.sulama_saati_uygun_mu(25)

        ilk_tarih = self.damla.schedule_date
        self.assertTrue(self.damla.plan_tarihini_ertele(3))
        self.assertEqual((self.damla.schedule_date - ilk_tarih).days, 3)
        with self.assertRaises(ValueError):
            self.damla.plan_tarihini_ertele(0)

        self.assertEqual(self.damla.gubre_enjeksiyon_ml(0), 0.0)
        self.assertGreater(self.damla.gubre_enjeksiyon_ml(30), 0.0)
        self.assertGreater(self.yagmurlama.atis_yaricapi_metre(3.0), 0.0)
        self.assertGreater(self.salma.tahmini_emilim_dakika(25), 0.0)

        self.depo.plan_ekle(self.damla)
        self.depo.plan_ekle(self.yagmurlama)
        self.assertEqual(self.depo.duruma_gore_toplam_litre("planned"), self.depo.toplam_maliyet_tahmini(1))
        self.assertEqual(len(self.depo.tarihteki_planlar(self.damla.schedule_date)), 1)
        self.assertTrue(self.depo.plani_kaldir("D-1"))
        self.assertFalse(self.depo.plani_kaldir("YOK-99"))
        with self.assertRaises(ValueError):
            self.depo.tarihteki_planlar("2026-12-09")

    def test_genel_istatistik_ozeti(self):
        from datetime import date

        self.depo.plan_ekle(self.damla)
        self.depo.plan_ekle(self.yagmurlama)
        ozet = self.depo.genel_istatistik_ozeti(date(2099, 1, 1))
        self.assertEqual(ozet["toplam_plan"], 2)
        self.assertEqual(ozet["gecikmis_plan_sayisi"], 2)
        self.assertIsNotNone(ozet["en_yuksek_plan_id"])

if __name__ == "__main__":
    unittest.main()

    
