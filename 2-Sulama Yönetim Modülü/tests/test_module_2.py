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
        
if __name__ == "__main__":
    unittest.main()

    
