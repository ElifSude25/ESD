import unittest
import os
import tempfile
from modul_3.base import HarvestBase
from modul_3.subclasses import GrainHarvest, VegetableHarvest, FruitHarvest
from modul_3.repository import HarvestRepository
from modul_3.service import HarvestService
from modul_3 import exceptions as exc

#Test icin sahte parsel arayuzu
class FakeFieldGateway:
#Hasada hazir parsellerin kumesi disaridan verilir
    def __init__(self, ready_fields):
        self.ready_fields = set(ready_fields)
        self.released = []

#Parsel hasada hazir mi kontrol eder
    def is_harvest_ready(self, field_id):
        return field_id in self.ready_fields

#Parseli bos listesine ekler.
    def release_field(self, field_id):
        self.released.append(field_id)

#Varsayilan degerlerle tahil kaydi
def make_grain(**overrides):
    data = {"harvest_id": 1, "field_id": 1, "crop_name": "Wheat", "amount_kg": 1000, "quality": "yuksek", "moisture_percent": 12}
    data.update(overrides)
    return GrainHarvest(**data)

#Varsayilan degerlerle sebze kaydi
def make_vegetable(**overrides):
    data = {"harvest_id": 2, "field_id": 2, "crop_name": "Tomato", "amount_kg": 1000, "quality": "orta", "shelf_life": 7}
    data.update(overrides)
    return VegetableHarvest(**data)

#Varsayilan degerlerla meyve kaydi
def make_fruit(**overrides):
    data = {"harvest_id": 3, "field_id": 3, "crop_name": "Apple", "amount_kg": 1000, "quality": "orta", "caliber": 70}
    data.update(overrides)
    return FruitHarvest(**data)

#Hasat kaydi olusturma testlerinin sinifi
class TestCreation(unittest.TestCase):
#Tahil kaydi testi
    def test_grain_stores_fields(self):
        record = make_grain()
        self.assertEqual((record.harvest_id, record.field_id, record.crop_name), (1, 1, "Wheat"))
        self.assertEqual((record.amount_kg, record.quality, record.moisture_percent), (1000, "yuksek", 12))

#Sebze raf omru testi
    def test_vegetable_stores_shelf_life(self):
        self.assertEqual(make_vegetable(shelf_life=5).shelf_life, 5)

#Meyve kalibre testi
    def test_fruit_stores_caliber(self):
        self.assertEqual(make_fruit(caliber=65).caliber, 65)

#Yeni kayitlarda durum "kayitli" olarak baslamali
    def test_default_status_is_recorded(self):
        self.assertEqual(make_grain().status, "recorded")

#Baslangicta farkli bir durum verilerek baslarilabilir mi
    def test_initial_status_can_be_given(self):
        self.assertEqual(make_grain(status="stored").status, "stored")

#Urun adi bosluksuz
    def test_crop_name_is_stripped(self):
        self.assertEqual(make_grain(crop_name="  Wheat ").crop_name, "Wheat")

#Soyut sinif dogrudan olusturulamaz
    def test_abstract_base_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            HarvestBase(1, 1, "Wheat", 100, "yuksek")

#Alt sinif ornekleri da base sinifa dahil
    def test_subclasses_are_harvest_base(self):
        for record in (make_grain(), make_vegetable(), make_fruit()):
            self.assertIsInstance(record, HarvestBase)

#Gecersiz giris testleri
class TestValidation(unittest.TestCase):
#Gecersiz miktarlar reddedilir
    def test_invalid_amount_rejected(self):
        for value in [0, -5, -0.1, "10", None, True, []]:
            with self.subTest(value=value):
                with self.assertRaises(exc.DataError):
                    make_grain(amount_kg=value)

#ondalikli miktar kabul ediliyor mu
    def test_float_amount_accepted(self):
        self.assertEqual(make_grain(amount_kg=1.5).amount_kg, 1.5)

#Gecersiz kalite
    def test_invalid_status(self):
        for value in ["cokiyi", "", None, "YUKSEK"]:
            with self.subTest(value = value):
                with self.assertRaises(exc.DataError):
                    make_grain(quality = value)

#Gecersiz urun adi
    def test_invalid_crop_name(self):
        for value in ["", "   ", None, 5]:
            with self.subTest(value=value):
                with self.assertRaises(exc.DataError):
                    make_grain(crop_name=value)

#Gecersiz nem orani
    def test_invalid_moisture(self):
        for value in [-1, 101, "dry", None]:
            with self.subTest(value=value):
                with self.assertRaises(exc.DataError):
                    make_grain(moisture_percent=value)

#Gecersiz raf omru
    def test_invalid_shelf_life(self):
        for value in [0, -3, "5", None]:
            with self.subTest(value=value):
                with self.assertRaises(exc.DataError):
                    make_vegetable(shelf_life=value)

#Gecersiz kalibre
    def test_invalid_caliber(self):
        for value in [0, -3, "70", None]:
            with self.subTest(value=value):
                with self.assertRaises(exc.DataError):
                    make_fruit(caliber=value)

#Miktar setter'i sonradan atanan degeri de kontrol eder
    def test_amount_setter_validates(self):
        record = make_grain()
        with self.assertRaises(exc.DataError):
            record.amount_kg = -1
        record.amount_kg = 2000
        self.assertEqual(record.amount_kg, 2000)        

#Kalite setter'i sonradan atanan degeri de dogrular
    def test_quality_setter_validates(self):
        record = make_grain()
        with self.assertRaises(exc.DataError):
            record.quality = "cok iyi"
        record.quality = "dusuk"
        self.assertEqual(record.quality, "dusuk")  

#Dogrulama hatalari standart ValueError ile de yakalanabilir
    def test_validation_error_is_value_error(self):
        with self.assertRaises(ValueError):
            make_grain(amount_kg=0)

#Durum gecisi testleri
class TestStatusTransitions(unittest.TestCase):
#Izin verilen gecislerin testi
    def test_valid_transitions(self):
        for start, end in [("recorded", "stored"), ("recorded", "spoiled"), ("stored", "spoiled"), ("stored", "sold")]:
            with self.subTest(start=start, end=end):
                record = make_grain(status=start)
                record.update_status(end)
                self.assertEqual(record.status, end)

#Izin verilmeyen gecislerin testi
    def test_invalid_transition(self):
        pairs = [("recorded", "sold"), ("stored", "recorded"), ("spoiled", "stored"), ("spoiled", "sold"),("sold", "stored"), ("sold", "spoiled"), ("recorded", "recorded")]
        for start, end in pairs:
            with self.subTest(start=start, end=end):
                record = make_grain(status=start)
                with self.assertRaises(exc.StatusTransitionError):
                    record.update_status(end)
                self.assertEqual(record.status, start)

#Tanimsiz durum hata vermeli ve gecerli durumlari listelemeli
    def test_unknown_status_lists_valid_statuses(self):
        record = make_grain()
        with self.assertRaises(exc.DataError) as context:
            record.status = "archived"
        self.assertIn("stored", str(context.exception))

#Gecerli durum listesinin kopyasi
    def test_get_valid_statuses(self):
        statuses = HarvestBase.get_valid_statuses()
        statuses.append("archived")
        self.assertNotIn("archived", HarvestBase.valid_statuses)
        self.assertEqual(len(HarvestBase.get_valid_statuses()), 4) 

#Depo miktari testleri
class TestStock(unittest.TestCase):
#Miktarin bir kismi cıkarilirsa durum hala depoda olmali
    def test_partial_withdraw(self):
        record = make_grain(status = "stored")
        record.withdraw(400)
        self.assertEqual((record.remaining_kg, record.sold_kg, record.status), (600,400, "stored"))

#Tum stok alınırsa durum sold olmali
    def test_full_withdraw(self):
        record = make_grain(status="stored")
        record.withdraw(1000)
        self.assertEqual((record.remaining_kg, record.status), (0, "sold"))

#Stoktan fazla cikis
    def test_withdraw_more_than_stock(self):
        record = make_grain(status="stored")
        with self.assertRaises(exc.StockError):
            record.withdraw(1001)
        self.assertEqual(record.remaining_kg, 1000)

#Durumu stored olmayan urunden satilma denemesi
    def test_withdraw_without_stored(self):
        for status in ["recorded", "spoiled", "sold"]:
            with self.subTest(status=status):
                with self.assertRaises(exc.StatusTransitionError):
                    make_grain(status=status).withdraw(10)

#Gecersiz cikis miktari
    def test_invalid_withdraw_amount(self):
        record = make_grain(status="stored")
        for value in [0, -1, "5", None]:
            with self.subTest(value=value):
                with self.assertRaises(exc.DataError):
                    record.withdraw(value)

#ondalik kalan kontrolu
    def test_float_residue_does_not_block_sold_status(self):
        record = make_grain(amount_kg=0.3, status="stored")
        record.withdraw(0.1)
        record.withdraw(0.2)
        self.assertEqual((record.remaining_kg, record.status), (0, "sold"))

#Kalan veya satilan miktar atanamamali
    def test_remaining_and_sold_cant_be_changed(self):
        record = make_grain()
        with self.assertRaises(AttributeError):
            record.remaining_kg = 5
        with self.assertRaises(AttributeError):
            record.sold_kg = 5

#cokbicimlilik testleri
class TestPolymorphism(unittest.TestCase):
#Turlerin kalite hesabi kontrolu
    def test_evaluate_quality_for_type(self):
        degerler= [(make_grain(moisture_percent=12),"yuksek"),(make_grain(moisture_percent=16),"orta"),(make_grain(moisture_percent=20),"dusuk"),(make_vegetable(shelf_life=12),"yuksek"),(make_vegetable(shelf_life=7),"orta"),(make_vegetable(shelf_life=3),"dusuk"),(make_fruit(caliber=75),"yuksek"),(make_fruit(caliber=60),"orta"),(make_fruit(caliber=50),"dusuk")]
        for record,expected in degerler:
            with self.subTest(type=type(record).__name__, expected=expected):
                self.assertEqual(record.evaluate_quality(),expected)

#Her tur net miktari kendi fire kuraliyla hesaplar
    def test_calculate_net_amount_per_type(self):
        cases = [(make_grain(moisture_percent=12), 1000), (make_grain(moisture_percent=20), 940),(make_vegetable(shelf_life=3), 900), (make_vegetable(shelf_life=7), 980),(make_fruit(caliber=50), 850), (make_fruit(caliber=70), 950)]
        for record, expected in cases:
            with self.subTest(type=type(record).__name__, expected=expected):
                self.assertAlmostEqual(record.calculate_net_amount(), expected)

#Her tur bozulma riskini kendi mantigiyla hesaplar
    def test_spoilage_risk_per_type(self):
        cases = [(make_grain(moisture_percent=12.5), 0.5), (make_vegetable(shelf_life=20), 0.5),(make_vegetable(shelf_life=5), 1.0), (make_fruit(caliber=70), 0.2),(make_fruit(caliber=50), 0.4), (make_fruit(quality="dusuk", caliber=70), 0.6),(make_fruit(quality="dusuk", caliber=50), 0.8)]
        for record, expected in cases:
            with self.subTest(type=type(record).__name__, expected=expected):
                self.assertAlmostEqual(record.spoilage_risk(), expected)

#Risk degeri her zaman 0 ile 1 arasinda olmali
    def test_spoilage_risk_stays_in_range(self):
        records = [make_grain(moisture_percent=100), make_grain(moisture_percent=0.1),make_vegetable(shelf_life=1), make_vegetable(shelf_life=365),make_fruit(quality="dusuk", caliber=1)]
        for record in records:
            with self.subTest(type=type(record).__name__):
                self.assertTrue(0 <= record.spoilage_risk() <= 1)

#Ayni cagri farkli turlerde farkli sonuc verir
    def test_same_call_different_results(self):
        records = [make_grain(moisture_percent=20), make_vegetable(shelf_life=3), make_fruit(caliber=50)]
        results = [record.calculate_net_amount() for record in records]
        self.assertEqual(results, [940, 900, 850])

#Repository testleri
class TestRepository(unittest.TestCase):
    #Her testten once bos repository ve ornek kayitlar hazirlanir
    def setUp(self):
        self.repository = HarvestRepository()
        self.grain = make_grain()
        self.vegetable = make_vegetable()
        self.fruit = make_fruit()

 #Uc kaydi da repository'ye ekler
    def add_all(self):
        for record in (self.grain, self.vegetable, self.fruit):
            self.repository.add(record)

#Kayit eklenir ve ID ile bulunur
    def test_add_and_find_harvest_id(self):
        self.repository.add(self.grain)
        self.assertIs(self.repository.find_harvest_id(1), self.grain)

#Olmayan ID 
    def test_find_missing_returns_none(self):
        self.assertIsNone(self.repository.find_harvest_id(99))

#Ayni ID ile ikinci kayit reddedilir
    def test_duplicate_id_rejected(self):
        self.repository.add(self.grain)
        with self.assertRaises(exc.DuplicateError):
            self.repository.add(make_grain(crop_name="Barley"))
        self.assertEqual(len(self.repository.list_all()), 1)

#Kayit silme
    def test_remove(self):
        self.repository.add(self.grain)
        self.assertTrue(self.repository.remove(1))
        self.assertIsNone(self.repository.find_harvest_id(1))
        self.assertFalse(self.repository.remove(1))

#Urun adina gore filtre buyuk kucuk harf duyarsizligi var mi
    def test_filter_by_crop_is_case_insensitive(self):
        self.add_all()
        self.assertEqual(self.repository.find_crop("  wHeAt "), [self.grain])
        self.assertEqual(self.repository.find_crop("Corn"), [])

#Duruma gore filtreli liste 
    def test_list_by_status(self):
        self.add_all()
        self.fruit.update_status("stored")
        self.assertEqual(self.repository.list_by_status("stored"), [self.fruit])
        self.assertEqual(len(self.repository.list_by_status("recorded")), 2)

#Parsele gore filtre 
    def test_filter_by_field(self):
        self.add_all()
        self.assertEqual(self.repository.filter_by_field(2), [self.vegetable])
        self.assertEqual(self.repository.filter_by_field(99), [])

#Her seyin listesi
    def test_list_all_returns_copy(self):
        self.add_all()
        self.repository.list_all().clear()
        self.assertEqual(len(self.repository.list_all()), 3)

#Disaridan verilen kayitlarla repository kurma
    def test_from_records(self):
        repository = HarvestRepository.from_records([self.grain, self.fruit])
        self.assertEqual(len(repository.list_all()), 2)
        self.assertIsInstance(repository, HarvestRepository)

#Yinelenen ID'yi reddeder
    def test_from_records_rejects_duplicates(self):
        with self.assertRaises(exc.DuplicateError):
            HarvestRepository.from_records([self.grain, make_grain()])

#Bos listeyle bos repository kumra
    def test_from_records_empty(self):
        self.assertEqual(HarvestRepository.from_records([]).list_all(), [])

#Servis testleri
class TestService(unittest.TestCase):
#Her testten once sahte parsel arayuzlu servis hazirlanir
    def setUp(self):
        self.gateway = FakeFieldGateway(ready_fields=[1, 2, 3])
        self.service = HarvestService(HarvestRepository(), self.gateway)

#Tahil hasadi olusturur
    def create_grain(self, harvest_id=1, field_id=1, amount_kg=1000):
        return self.service.create_harvest_record("grain", harvest_id, field_id, "Wheat", amount_kg, "yuksek", 12)

#Tahil hasadi olusturup depoya alir
    def create_stored_grain(self, harvest_id=1, field_id=1, amount_kg=1000):
        record = self.create_grain(harvest_id, field_id, amount_kg)
        self.service.store(record)
        return record

#Her tur dogru alt sinifla olusturulurs
    def test_create_harvest_builds_correct_class(self):
        grain = self.service.create_harvest_record("grain", 1, 1, "Wheat", 100, "yuksek", 12)
        vegetable = self.service.create_harvest_record("vegetable", 2, 2, "Tomato", 100, "orta", 7)
        fruit = self.service.create_harvest_record("fruit", 3, 3, "Apple", 100, "orta", 70)
        self.assertEqual([type(r) for r in (grain, vegetable, fruit)], [GrainHarvest, VegetableHarvest, FruitHarvest])

#Hasat kaydi parseli bosaltir
    def test_create_harvest_releases_field(self):
        self.create_grain()
        self.assertEqual(self.gateway.released, [1])

#Hasada hazir olmayan parselden kayit alinamaz
    def test_create_harvest_rejects_unready_field(self):
        with self.assertRaises(exc.FieldNotReadyError):
            self.service.create_harvest_record("grain", 1, 99, "Wheat", 100, "yuksek", 12)
        self.assertEqual(self.service.repository.list_all(), [])
        self.assertEqual(self.gateway.released, [])

#Bilinmeyen tur 
    def test_create_harvest_rejects_unknown_kind(self):
        with self.assertRaises(exc.DataError):
            self.service.create_harvest_record("seed", 1, 1, "Sesame", 100, "dusuk", 1)

#Gecersiz veriyle kayit olusmaz ve parsel bosaltilmaz
    def test_invalid_data_does_not_release_field(self):
        with self.assertRaises(exc.DataError):
            self.service.create_harvest_record("grain", 1, 1, "Wheat", -5, "yuksek", 12)
        self.assertEqual(self.gateway.released, [])    

#Yinelenen ID kaydi ve ikinci parsel bosaltmayi engeller
    def test_duplicate_id_does_not_release_second_field(self):
        self.create_grain(harvest_id=1, field_id=1)
        with self.assertRaises(exc.DuplicateError):
            self.create_grain(harvest_id=1, field_id=2)
        self.assertEqual(self.gateway.released, [1])

#Parsel arayuzu verilmezse servis yine de calisir
    def test_service_without_gateway(self):
        service = HarvestService(HarvestRepository())
        record = service.create_harvest_record("fruit", 1, 5, "Apple", 100, "orta", 70)
        self.assertEqual(record.status, "recorded")

#Olmayan kayit
    def test_get_record_not_found(self):
        with self.assertRaises(exc.NonexistentHarvestError):
            self.service.get_record(99)

#Depodaki toplam yalnizca stored kayitlari sayar
    def test_total_stored_counts_only_stored(self):
        self.create_stored_grain(harvest_id=1, field_id=1, amount_kg=1000)
        self.create_grain(harvest_id=2, field_id=2, amount_kg=500)
        self.assertEqual(self.service.stored_total_amount(), 1000)

#Satistan sonra depo toplami dogruluk kontrolu
    def test_total_stored_after_partial_sale(self):
        self.create_stored_grain()
        self.service.sell_stock(1, 400)
        self.assertEqual(self.service.stored_total_amount(), 600)

#Ayni kayit iki kez depoya alinamaz
    def test_store_twice_rejected(self):
        record = self.create_stored_grain()
        with self.assertRaises(exc.StatusTransitionError):
            self.service.store(record)

#Bozulan urun isaretlenir ve bozulan toplama girer
    def test_mark_spoiled_and_total(self):
        record = self.create_stored_grain(amount_kg=800)
        self.service.spoiled(record)
        self.assertEqual((record.status, self.service.spoiled_total_amount(), self.service.stored_total_amount()), ("spoiled", 800, 0))

#Satilmis urun bozuldu olarak isaretlenemez
    def test_mark_spoiled_after_sold_rejected(self):
        record = self.create_stored_grain()
        self.service.sell_stock(1, 1000)
        with self.assertRaises(exc.StatusTransitionError):
            self.service.spoiled(record)        

#Bozulan urunun yalnizca kalan kismi bozulmus sayilir
    def test_spoiled_total_uses_remaining_amount(self):
        record = self.create_stored_grain()
        self.service.sell_stock(1, 300)
        self.service.spoiled(record)
        self.assertEqual(self.service.spoiled_total_amount(), 700)

#Satilan toplam tum kayitlardaki satislari toplar
    def test_sold_total_amount(self):
        self.create_stored_grain(harvest_id=1, field_id=1)
        self.create_stored_grain(harvest_id=2, field_id=2)
        self.service.sell_stock(1, 300)
        self.service.sell_stock(2, 1000)
        self.assertEqual(self.service.sold_total_amount(), 1300)

#Kaliteye gore listeleme dogru kayitlari verir
    def test_list_by_quality(self):
        high = self.create_grain(harvest_id=1, field_id=1)
        self.service.create_harvest_record("fruit", 2, 2, "Apple", 100, "dusuk", 70)
        self.assertEqual(self.service.quality_list("yuksek"), [high])
        self.assertEqual(self.service.quality_list("orta"), [])

#Parsel verim raporu toplam ve dekar basina degeri hesaplar
    def test_yield_report_by_field(self):
        self.create_grain(harvest_id=1, field_id=1, amount_kg=1000)
        self.create_grain(harvest_id=2, field_id=1, amount_kg=500)
        report = self.service.yield_per_plot(1, area_decare=50)
        self.assertEqual((report["record_count"], report["total_kg"], report["kg_per_decare"]), (2, 1500, 30.0))

#Hasat kaydi olmayan parselin raporu sifirdir
    def test_yield_report_empty_field(self):
        report = self.service.yield_per_plot(3, area_decare=10)
        self.assertEqual((report["record_count"], report["total_kg"], report["kg_per_decare"]), (0, 0, 0))

#Gecersiz alan degeri reddedilir
    def test_yield_per_decare_rejects_invalid_area(self):
        for value in [0, -5]:
            with self.subTest(value=value):
                with self.assertRaises(exc.DataError):
                    HarvestService.yield_per_decare(100, value)

#Kilogram ton'a cevrilir
    def test_kg_to_ton(self):
        self.assertEqual(HarvestService.kg_to_ton(2500), 2.5)

#Stok kontrolu yalnizca depodaki yeterli miktar icin True verir
    def test_has_enough_stock(self):
        self.create_stored_grain(harvest_id=1, field_id=1)
        self.create_grain(harvest_id=2, field_id=2)
        self.assertTrue(self.service.has_enough_stock(1, 1000))
        self.assertFalse(self.service.has_enough_stock(1, 1001))
        self.assertFalse(self.service.has_enough_stock(2, 10))

#Satis stoktan duser, fazla satis reddedilir
    def test_sell_from_stock(self):
        record = self.create_stored_grain()
        self.service.sell_stock(1, 700)
        self.assertEqual(record.remaining_kg, 300)
        with self.assertRaises(exc.StockError):
            self.service.sell_stock(1, 301)
        self.assertEqual(record.remaining_kg, 300)

#Olmayan kayittan satis yapilamaz
    def test_sell_from_unknown_record(self):
        with self.assertRaises(exc.NonexistentHarvestError):
            self.service.sell_stock(99, 10)

#Toplam net miktar her turun kendi hesabini toplar
    def test_total_net_amount(self):
        self.service.create_harvest_record("grain", 1, 1, "Wheat", 1000, "yuksek", 20)
        self.service.create_harvest_record("vegetable", 2, 2, "Tomato", 1000, "orta", 3)
        self.service.create_harvest_record("fruit", 3, 3, "Apple", 1000, "orta", 50)
        self.assertAlmostEqual(self.service.total_amount(), 940 + 900 + 850)

        #Kalite raporu her kaydin kendi hesabini listeler
    def test_quality_report(self):
        self.service.create_harvest_record("grain", 1, 1, "Wheat", 100, "dusuk", 12)
        self.service.create_harvest_record("vegetable", 2, 2, "Tomato", 100, "yuksek", 3)
        self.assertEqual(self.service.quality_report(), [(1, "yuksek"), (2, "dusuk")])

#Kalite yeniden degerlendirmesi kaydin kalitesini gunceller
    def test_reassess_quality(self):
        self.service.create_harvest_record("grain", 1, 1, "Wheat", 100, "dusuk", 12)
        self.assertEqual(self.service.reassess_quality(1).quality, "yuksek")

#Riskli kayitlar yalnizca depodakiler arasindan secilir
    def test_at_risk_records_only_from_storage(self):
        self.service.create_harvest_record("grain", 1, 1, "Wheat", 100, "yuksek", 12)
        risky = self.service.create_harvest_record("vegetable", 2, 2, "Tomato", 100, "orta", 4)
        self.service.create_harvest_record("grain", 3, 3, "Corn", 100, "dusuk", 24)
        self.service.store(self.service.get_record(1))
        self.service.store(risky)
        self.assertEqual(self.service.at_risk_records(0.5), [risky])

#Gecersiz risk esigi reddedilir
    def test_at_risk_records_rejects_invalid_threshold(self):
        for value in [-0.1, 1.5]:
            with self.subTest(value=value):
                with self.assertRaises(exc.DataError):
                    self.service.at_risk_records(value)

#Sozluge cevirme testleri
class TestSerialization(unittest.TestCase):
#Her tur kendi ozel alanini sozluge ekler
    def test_to_dict_includes_type_specific_field(self):
        self.assertEqual(make_grain().to_dict()["moisture_percent"], 12)
        self.assertEqual(make_vegetable().to_dict()["shelf_life"], 7)
        self.assertEqual(make_fruit().to_dict()["caliber"], 70)

#Ortak alanlar her turun sozlugunde bulunur
    def test_to_dict_includes_common_fields(self):
        data = make_grain().to_dict()
        for key in ["harvest_id", "field_id", "crop_name", "amount_kg", "quality", "status"]:
            with self.subTest(key=key):
                self.assertIn(key, data)

#to_dict ve from_dict gidis donus ayni kaydi verir
    def test_round_trip(self):
        for record in (make_grain(), make_vegetable(), make_fruit(status="stored")):
            with self.subTest(type=type(record).__name__):
                copy = type(record).from_dict(record.to_dict())
                self.assertEqual(copy.to_dict(), record.to_dict())
                self.assertIsNot(copy, record)

#Soyut sinifta from_dict hata verir
    def test_from_dict_on_abstract_base_fails(self):
        with self.assertRaises(TypeError):
            HarvestBase.from_dict(make_grain().to_dict())

#Eksik anahtarli sozlukten kayit uretilemez
    def test_from_dict_missing_key_fails(self):
        data = make_grain().to_dict()
        del data["amount_kg"]
        with self.assertRaises(TypeError):
            GrainHarvest.from_dict(data)

#Ozel hata siniflari testleri
class TestExceptions(unittest.TestCase):
#Tum ozel hatalar HarvestError'dan turemistir
    def test_all_inherit_harvest_error(self):
        for error_class in [exc.DataError, exc.StatusTransitionError, exc.StockError,exc.DuplicateError, exc.NonexistentHarvestError, exc.FieldNotReadyError]:
            with self.subTest(error=error_class.__name__):
                self.assertTrue(issubclass(error_class, exc.HarvestError))

#Dogrulama ve is kurali hatalari ValueError ile de yakalanir
    def test_value_error_compatibility(self):
        for error_class in [exc.DataError, exc.StatusTransitionError,exc.StockError, exc.DuplicateError]:
            with self.subTest(error=error_class.__name__):
                self.assertTrue(issubclass(error_class, ValueError))

#Kayit bulunamadi hatasi LookupError'dur
    def test_not_found_is_lookup_error(self):
        self.assertTrue(issubclass(exc.NonexistentHarvestError, LookupError))

#Stok gecmisi, JSON ve depo ozeti testleri
class TestExtendedFeatures(unittest.TestCase):
#Kayit olusturma, depolama ve satis gecmise kaydedilir
    def test_history_tracks_lifecycle(self):
        record = make_grain(amount_kg=500)
        record.update_status("stored")
        record.withdraw(200)
        actions = [entry["action"] for entry in record.get_history()]
        self.assertEqual(actions, ["created", "status_changed", "withdrawn"])

#Gecmis listesinin disaridan degistirilmesi ic veriyi bozmaz
    def test_get_history_returns_copy(self):
        record = make_grain()
        history = record.get_history()
        history.clear()
        self.assertEqual(len(record.get_history()), 1)

#JSON dosyasina kaydetme ve geri yukleme ayni kayitlari verir
    def test_save_and_load_json(self):
        repo = HarvestRepository.from_records([make_grain(), make_vegetable(), make_fruit(status="stored")])
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "harvests.json")
            repo.save_to_json(path)
            loaded = HarvestRepository.load_from_json(path)
            self.assertEqual(len(loaded.list_all()), 3)
            self.assertIsInstance(loaded.find_harvest_id(1), GrainHarvest)
            self.assertEqual(loaded.find_harvest_id(3).status, "stored")

#Olmayan veya bozuk JSON dosyasi DataError firlatir
    def test_load_invalid_json_raises_data_error(self):
        with self.assertRaises(exc.DataError):
            HarvestRepository.load_from_json("olmayan_dosya_12345.json")
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "broken.json")
            with open(path, "w", encoding="utf-8") as file:
                file.write("{bozuk json")
            with self.assertRaises(exc.DataError):
                HarvestRepository.load_from_json(path)

#Depo ozeti raporu miktarlari dogru hesaplar
    def test_warehouse_summary(self):
        service = HarvestService(HarvestRepository())
        grain = service.create_harvest_record("grain", 1, 1, "Wheat", 1000, "yuksek", 20)
        fruit = service.create_harvest_record("fruit", 2, 2, "Apple", 500, "orta", 70)
        service.store(grain)
        service.store(fruit)
        service.sell_stock(1, 500)
        summary = service.warehouse_summary()
        self.assertEqual(summary["stored_count"], 2)
        self.assertEqual(summary["gross_kg"], 1000)
        self.assertAlmostEqual(summary["net_kg"], 470 + 475)
        self.assertEqual(summary["by_quality"], {"yuksek": 500, "orta": 500, "dusuk": 0})
        self.assertEqual(summary["by_type"], {"GrainHarvest": 500, "FruitHarvest": 500})

#Ek depo filtreleri ve toplu servis islemleri testleri
class TestAdditionalOperations(unittest.TestCase):
#Minimum kalan miktar filtresi, durum bazli toplu silme ve sayim testleri
    def test_repository_min_remaining_and_bulk_remove(self):
        grain = make_grain(amount_kg=1000, status="stored")
        grain.withdraw(700)
        veg = make_vegetable(amount_kg=800, status="stored")
        fruit = make_fruit(amount_kg=200,status="spoiled")
        repo = HarvestRepository.from_records([grain, veg, fruit])
        self.assertEqual(repo.count(), 3)
        self.assertEqual(repo.filter_by_min_remaining(500), [veg])
        self.assertEqual(repo.remove_by_status("spoiled"), 1)
        self.assertEqual(repo.count(), 2)

#Toplam fire kaybi brut ve net farkini dogru hesaplar
    def test_total_loss_amount(self):
        service = HarvestService(HarvestRepository())
        service.create_harvest_record("grain", 1, 1, "Wheat", 1000, "orta", 20)
        service.create_harvest_record("vegetable", 2, 2, "Tomato", 1000, "dusuk", 3)
        self.assertAlmostEqual(service.total_loss_amount(), 60 + 100)

#En yuksek riskli urun secimi bos depoda None, dolu depoda en riskli kaydi verir
    def test_highest_risk_record(self):
        service = HarvestService(HarvestRepository())
        self.assertIsNone(service.highest_risk_record())
        service.create_harvest_record("grain", 1, 1, "Wheat", 500, "yuksek", 10)
        high_risk = service.create_harvest_record("vegetable", 2, 2, "Tomato", 500, "orta", 4)
        service.store_batch([1, 2])
        self.assertIs(service.highest_risk_record(), high_risk)

#Urun bazli ozet raporu uretim, kalan stok ve satis miktarlarini dogru toplar
    def test_crop_summary(self):
        service = HarvestService(HarvestRepository())
        r1 = service.create_harvest_record("grain", 1, 1, "Wheat", 1000, "yuksek", 12)
        service.create_harvest_record("grain", 2, 2, "wheat", 500, "orta", 15)
        service.store(r1)
        service.sell_stock(1, 300)
        summary = service.crop_summary("WHEAT")
        self.assertEqual((summary["record_count"], summary["total_kg"], summary["remaining_kg"], summary["sold_kg"]), (2, 1500, 700, 300))

#Parsel transferi sadece recorded durumundayken ve gecerli ID ile yapilir
    def test_transfer_field_record(self):
        service = HarvestService(HarvestRepository())
        record = service.create_harvest_record("fruit", 1, 1, "Apple", 400, "orta", 65)
        service.transfer_field_record(1, 8)
        self.assertEqual(record.field_id, 8)
        with self.assertRaises(exc.DataError):
            service.transfer_field_record(1, 0)
        service.store(record)
        with self.assertRaises(exc.StatusTransitionError):
            service.transfer_field_record(1, 9)

if __name__ == "__main__":
    unittest.main()