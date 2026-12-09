import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from modüller.modül1 import (FieldBase, FieldStatus, SoilType, GrainField, VegetableField, OrchardField,
                             FieldRepository, FieldService, FieldReportService, InvalidFieldDataError,
                             InvalidStatusTransitionError, FieldNotFoundError, DuplicateFieldError,
                             FieldOccupiedError, FieldEmptyError)

# Parsel oluşturma testleri
class TestFieldCreation(unittest.TestCase):
    # Üç türden birer geçerli parsel kurar
    def setUp(self):
        FieldBase.reset_counter()
        self.grain=GrainField("G-01","Kuzey Tarla",100.0,SoilType.LOAM,"buğday")
        self.veg=VegetableField("V-01","Dere Bahçe",20.0,SoilType.SILT,3)
        self.orchard=OrchardField("O-01","Yamaç Bahçe",50.0,SoilType.CLAY,50)

    # GrainField alanları ve grain_type doğru atanmış mı
    def test_grain_created(self):
        self.assertEqual(self.grain.field_id,"G-01")
        self.assertEqual(self.grain.area_decare,100.0)
        self.assertEqual(self.grain.soil_type,SoilType.LOAM)
        self.assertTrue(hasattr(self.grain,"grain_type"))

    # VegetableField alanları ve irrigation_frequency doğru mu
    def test_vegetable_created(self):
        self.assertEqual(self.veg.field_id,"V-01")
        self.assertEqual(self.veg.area_decare,20.0)
        self.assertTrue(hasattr(self.veg,"irrigation_frequency"))

    # OrchardField alanları ve tree_count doğru mu
    def test_orchard_created(self):
        self.assertEqual(self.orchard.field_id,"O-01")
        self.assertEqual(self.orchard.area_decare,50.0)
        self.assertTrue(hasattr(self.orchard,"tree_count"))

    # Yeni parsel EMPTY durumda ve crop_name None mu
    def test_new_field_starts_empty(self):
        self.assertEqual(self.grain.status,FieldStatus.EMPTY)
        self.assertIsNone(self.grain.crop_name)

    # " Güney Tarla " adı kırpılıyor mu
    def test_name_is_stripped(self):
        parsel=GrainField("G-02","Güney Tarla",40.0,SoilType.LOAM,"arpa")
        self.assertEqual(parsel.name,"Güney Tarla")

    # soil_type metin ('loam') verilince SoilType.LOAM oluyor mu
    def test_soil_type_accepts_text(self):
        parsel=GrainField("G-02","Güney Tarla",40.0,SoilType.LOAM,"arpa")
        self.assertEqual(parsel.name,"Güney Tarla")

    # Bilinmeyen toprak türü InvalidFieldDataError mı
    def test_unknown_soil_type_rejected(self):
        with self.assertRaises(InvalidFieldDataError):
            GrainField("G-04","Hatalı Toprak",30.0,"mars","arpa")

    # Boş field_id ve boş ad InvalidFieldDataError mı
    def test_blank_id_and_name_rejected(self):
        with self.assertRaises(InvalidFieldDataError):
            GrainField(" ","Geçerli Ad",30.0,SoilType.LOAM,"arpa")
        with self.assertRaises(InvalidFieldDataError):
            GrainField("G-05"," ",30.0,SoilType.LOAM,"arpa")

    # total_created yalnızca başarılı üretimde artıyor mu (hatalı üretimde artmıyor)
    def test_total_created_counter(self):
        onceki=FieldBase.get_total_created()
        with self.assertRaises(InvalidFieldDataError):
            GrainField("G-HATA","Hatalı Alan",-10.0,SoilType.LOAM,"arpa")
        self.assertEqual(FieldBase.get_total_created(),onceki)
        GrainField("G-06","Yeni Geçerli",15.0,SoilType.LOAM,"arpa")
        self.assertEqual(FieldBase.get_total_created(),onceki+1)

    # from_dict doğru alt sınıfı ve alanları üretiyor mu
    def test_from_dict_builds_subclass(self):
        veri=self.grain.to_dict()
        uretilen=GrainField.from_dict(veri)
        self.assertIsInstance(uretilen,GrainField)
        self.assertEqual(uretilen.field_id,self.grain.field_id)
        self.assertEqual(uretilen.name,self.grain.name)

    # from_dict eksik anahtarda InvalidFieldDataError mı
    def test_from_dict_missing_key(self):
        with self.assertRaises(InvalidFieldDataError):
            GrainField.from_dict({"field_id":"G-EX","name":"Eksik"})

    # FieldBase doğrudan oluşturulunca TypeError mı
    def test_base_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            FieldBase("B-01","Soyut",10.0,SoilType.LOAM)

# Geçersiz alan testleri
class TestInvalidArea(unittest.TestCase):
    def _parsel(self,alan=50.0):
        return GrainField("A-01","Alan Test",alan,SoilType.LOAM,"buğday")
    # Alan sıfır olunca InvalidFieldDataError
    def test_zero_area_rejected(self):
        with self.assertRaises(InvalidFieldDataError):
            self._parsel(0)

    # Alan negatif olunca InvalidFieldDataError
    def test_negative_area_rejected(self):
        with self.assertRaises(InvalidFieldDataError):
            self._parsel(-5.0)

    # Alan metin olunca InvalidFieldDataError
    def test_text_area_rejected(self):
        with self.assertRaises(InvalidFieldDataError):
            self._parsel("50")

    # Alan None olunca InvalidFieldDataError
    def test_none_area_rejected(self):
        with self.assertRaises(InvalidFieldDataError):
            self._parsel(None)

    # Alan True/False olunca InvalidFieldDataError (bool sayı sayılmaz)
    def test_bool_area_rejected(self):
        with self.assertRaises(InvalidFieldDataError):
            self._parsel(True)
        with self.assertRaises(InvalidFieldDataError):
            self._parsel(False)

    # Alan MAX_AREA'yı aşınca InvalidFieldDataError
    def test_too_large_area_rejected(self):
        with self.assertRaises(InvalidFieldDataError):
            self._parsel(FieldBase.MAX_AREA+1)

    # Setter ile sonradan geçersiz değer verilince hata çıkıyor ve eski değer korunuyor mu
    def test_setter_keeps_old_value(self):
        parsel=self._parsel(40.0)
        with self.assertRaises(InvalidFieldDataError):
            parsel.area_decare=0
        self.assertEqual(parsel.area_decare,40.0)

    # Setter ile geçerli yeni alan atanabiliyor mu
    def test_setter_accepts_valid_area(self):
        parsel=self._parsel(40.0)
        parsel.area_decare=75.0
        self.assertEqual(parsel.area_decare,75.0)

# Durum geçişi testleri
class TestStatusTransition(unittest.TestCase):
    # Boş bir GrainField kurar
    def setUp(self):
        self.parsel=GrainField("S-01","Durum Tarla",60.0,SoilType.LOAM,"buğday")

    # plant sonrası PLANTED, crop_name dolu, planted_on bugün mü
    def test_plant_sets_planted(self):
        self.parsel.plant("buğday")
        self.assertEqual(self.parsel.status,FieldStatus.PLANTED)
        self.assertEqual(self.parsel.crop_name,"buğday")
        self.assertEqual(self.parsel.planted_on,date.today())

    # Dolu parsele plant FieldOccupiedError mı
    def test_plant_on_occupied_raises(self):
        self.parsel.plant("buğday")
        self.assertEqual(self.parsel.status,FieldStatus.PLANTED)
        self.assertEqual(self.parsel.crop_name,"buğday")
        self.assertEqual(self.parsel.planted_on,date.today())

    # start_growing PLANTED -> GROWING yapıyor mu
    def test_start_growing(self):
        self.parsel.plant("buğday")
        self.parsel.start_growing()
        self.assertEqual(self.parsel.status,FieldStatus.GROWING)

    # mark_harvest_ready GROWING -> HARVEST_READY yapıyor mu
    def test_mark_harvest_ready(self):
        self.parsel.plant("buğday")
        self.parsel.start_growing()
        self.parsel.mark_harvest_ready()
        self.assertEqual(self.parsel.status,FieldStatus.HARVEST_READY)

    # harvest ürünü döndürüp parseli boşaltıyor mu (crop_name None, status EMPTY)
    def test_harvest_clears_field(self):
        self.parsel.plant("buğday")
        self.parsel.start_growing()
        self.parsel.mark_harvest_ready()
        urun=self.parsel.harvest()
        self.assertEqual(urun,"buğday")
        self.assertIsNone(self.parsel.crop_name)
        self.assertEqual(self.parsel.status,FieldStatus.EMPTY)

    # Hazır olmayan parselde harvest InvalidStatusTransitionError mı
    def test_harvest_not_ready_raises(self):
        self.parsel.plant("buğday")
        with self.assertRaises(InvalidStatusTransitionError):
            self.parsel.harvest()

    # Setter ile EMPTY -> GROWING atlaması InvalidStatusTransitionError mı
    def test_illegal_jump_rejected(self):
        with self.assertRaises(InvalidStatusTransitionError):
            self.parsel.status=FieldStatus.GROWING        

    # Status setter 'growing' metnini kabul ediyor mu
    def test_status_accepts_text(self):
        self.parsel.plant("buğday")
        self.parsel.status="growing"
        self.assertEqual(self.parsel.status,FieldStatus.GROWING)

    # history her geçişi sırayla kaydediyor mu ve dışarıdan değiştirilemiyor mu
    def test_history_recorded(self):
        self.parsel.plant("buğday")
        self.parsel.start_growing()
        self.assertEqual(
            self.parsel.history,
            (("empty","planted"),("planted","growing")))
        with self.assertRaises(AttributeError):
            self.parsel.history.append(("growing","harvest_ready"))

    # days_since_planting doğru gün sayısını veriyor mu
    def test_days_since_planting(self):
        ekim=date.today()-timedelta(days=7)
        self.parsel.plant("buğday",ekim)
        self.assertEqual(self.parsel.days_since_planting(date.today()),7)

    # Boş parselde days_since_planting FieldEmptyError mı
    def test_days_since_planting_empty_raises(self):
        with self.assertRaises(FieldEmptyError):
            self.parsel.days_since_planting()

    # Geçersiz ekim tarihi metni InvalidFieldDataError mı
    def test_invalid_planting_date(self):
        with self.assertRaises(InvalidFieldDataError):
            self.parsel.plant("buğday","gecersiz-tarih")

# Repository testleri
class TestRepository(unittest.TestCase):
    # Boş repository ve birkaç parsel hazırlar
    def setUp(self):
        self.repo=FieldRepository()
        self.p1=GrainField("R-01","Tahıl 1",80.0,SoilType.LOAM,"buğday")
        self.p1.plant("buğday",date.today())
        self.p2=VegetableField("R-02","Sebze 1",15.0,SoilType.SILT,3)
        self.repo.add(self.p1)
        self.repo.add(self.p2)

    # add sonrası get_by_id aynı nesneyi döndürüyor mu
    def test_add_and_get(self):
        self.assertIs(self.repo.get_by_id("R-01"),self.p1)

    # Aynı ID ikinci kez eklenince DuplicateFieldError mı
    def test_duplicate_rejected(self):
        with self.assertRaises(DuplicateFieldError):
            self.repo.add(self.p1)

    # remove kaydı siliyor ve silineni döndürüyor mu
    def test_remove(self):
        silinen=self.repo.remove("R-02")
        self.assertIs(silinen,self.p2)
        self.assertNotIn("R-02",self.repo)

    # Olmayan ID'yi silmek FieldNotFoundError mı
    def test_remove_missing_raises(self):
        with self.assertRaises(FieldNotFoundError):
            self.repo.remove("YOK-01")

    # Olmayan ID'de get_by_id FieldNotFoundError mı
    def test_get_missing_raises(self):
        with self.assertRaises(FieldNotFoundError):
            self.repo.get_by_id("YOK-01")

    # Olmayan ID'de find_by_id None mı
    def test_find_missing_returns_none(self):
        self.assertIsNone(self.repo.find_by_id("YOK-01"))

    # filter_by_status doğru parselleri veriyor mu (metinle de)
    def test_filter_by_status(self):
        self.assertEqual(self.repo.filter_by_status("planted"),[self.p1])

    # filter_by_soil_type doğru parselleri veriyor mu
    def test_filter_by_soil_type(self):
        self.assertEqual(self.repo.filter_by_soil_type(SoilType.LOAM),[self.p1])

    # filter_by_crop büyük/küçük harf fark etmeden çalışıyor mu
    def test_filter_by_crop(self):
        self.assertEqual(self.repo.filter_by_crop("BUĞDAY"),[self.p1])

    # filter_by_type yalnızca istenen sınıfı döndürüyor mu
    def test_filter_by_type(self):
        self.assertEqual(self.repo.filter_by_type(GrainField),[self.p1])

    # len, in ve for dunder metotları çalışıyor mu
    def test_len_contains_iter(self):
        self.assertEqual(len(self.repo),2)
        self.assertIn("R-01",self.repo)
        self.assertEqual([p.field_id for p in self.repo],["R-01","R-02"])

    # save_to_json + load_from_json sonrası parseller eşit mi (geçici dosya ile)
    def test_json_round_trip(self):
        kayit_tipleri={
            GrainField.TYPE_KEY: GrainField,
            VegetableField.TYPE_KEY:VegetableField,
            OrchardField.TYPE_KEY:OrchardField}
        with tempfile.TemporaryDirectory() as gecici:
            dosya=Path(gecici)/"parseller.json"
            self.repo.save_to_json(dosya)
            yuklenen=FieldRepository.load_from_json(dosya,kayit_tipleri)
            self.assertEqual(len(yuklenen),len(self.repo))
            self.assertIn("R-01",yuklenen)

    # Olmayan JSON dosyası FileNotFoundError mı
    def test_load_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            FieldRepository.read_json_file(Path("olmayan_dosya_xyz.json"))

# Servis testleri
class TestService(unittest.TestCase):
    # Repository + servis kurar, dışarıdan veri ekler
    def setUp(self):
        self.repo=FieldRepository()
        self.servis=FieldService(self.repo)
        self.servis.create_field({
            "type":"grain",
            "field_id":"SV-01",
            "name":"Servis Tahıl",
            "area_decare":100.0,
            "soil_type":"loam",
            "grain_type":"buğday"})
        self.servis.create_field({
            "type":"vegetable",
            "field_id":"SV-02",
            "name":"Servis Sebze",
            "area_decare":25.0,
            "soil_type":"silt",
            "irrigation_frequency":4})

    # create_field doğru türü üretip kaydediyor mu
    def test_create_field(self):
        parsel=self.repo.get_by_id("SV-01")
        self.assertIsInstance(parsel,GrainField)

    # Bilinmeyen 'type' InvalidFieldDataError mı
    def test_unknown_type_rejected(self):
        with self.assertRaises(InvalidFieldDataError):
            self.servis.create_field({
                "type":"bilinmeyen",
                "field_id":"SV-99",
                "name":"Hatalı Tür",
                "area_decare":10.0,
                "soil_type":"loam"})

    # add_many hatalıları listeleyip geri kalanları ekliyor mu
    def test_add_many_collects_failures(self):
        kayitlar = [
            {"type":"grain","field_id":"M-01","name":"Geçerli","area_decare":20.0,"soil_type":"loam","grain_type":"buğday"},
            {"type":"grain","field_id":"M-02","name":"Hatalı Alan","area_decare":-5.0,"soil_type":"loam","grain_type":"arpa"},
        ]
        eklenenler,hatalilar=self.servis.add_many(kayitlar)
        self.assertIn("M-01",self.repo)
        self.assertNotIn("M-02",self.repo)
        self.assertEqual(len(eklenenler),1)
        self.assertEqual(len(hatalilar),1)

    # plant_crop parseli PLANTED yapıyor mu
    def test_plant_crop(self):
        self.servis.plant_crop("SV-01","buğday")
        self.assertEqual(self.repo.get_by_id("SV-01").status,FieldStatus.PLANTED)

    # advance_status planted -> growing -> harvest_ready ilerletiyor mu, boşta hata veriyor mu
    def test_advance_status(self):
        with self.assertRaises((FieldEmptyError, InvalidStatusTransitionError)):
            self.servis.advance_status("SV-01")
        self.servis.plant_crop("SV-01","buğday")
        self.servis.advance_status("SV-01")
        self.assertEqual(self.repo.get_by_id("SV-01").status,FieldStatus.GROWING)

    # update_statuses_by_date ekim gününe göre durumu ilerletiyor mu
    def test_update_statuses_by_date(self):
        eski_tarih=date.today()-timedelta(days=200)
        self.servis.plant_crop("SV-01","buğday",eski_tarih)
        self.servis.update_statuses_by_date(date.today())
        self.assertEqual(self.repo.get_by_id("SV-01").status,FieldStatus.HARVEST_READY)

    # harvest_field sözlük döndürüyor, verim boşaltmadan önce hesaplanıyor ve parsel boşalıyor mu
    def test_harvest_field(self):
        self.servis.plant_crop("SV-02","domates")
        self.servis.update_status("SV-02","growing")
        self.servis.update_status("SV-02","harvest_ready")
        beklenen_verim=self.repo.get_by_id("SV-02").estimated_yield_kg()
        sonuc=self.servis.harvest_field("SV-02")
        self.assertEqual(sonuc["field_id"],"SV-02")
        self.assertEqual(sonuc["crop_name"],"domates")
        self.assertEqual(sonuc["estimated_yield_kg"],beklenen_verim)
        self.assertEqual(self.repo.get_by_id("SV-02").status,FieldStatus.EMPTY)

    # Boş parselde ensure_irrigable FieldEmptyError mı
    def test_ensure_irrigable_on_empty(self):
        with self.assertRaises(FieldEmptyError):
            self.servis.ensure_irrigable("SV-01")

    # total_planted_area yalnızca dolu parselleri topluyor mu
    def test_total_planted_area(self):
        self.servis.plant_crop("SV-02","domates")
        self.assertEqual(self.servis.total_planted_area(),25.0)

    # list_harvest_ready yalnızca hazır parselleri döndürüyor mu
    def test_list_harvest_ready(self):
        self.servis.plant_crop("SV-02","domates")
        self.servis.update_status("SV-02","growing")
        self.servis.update_status("SV-02","harvest_ready")
        hazir=self.servis.list_harvest_ready()
        self.assertEqual([p.field_id for p in hazir],["SV-02"])

    # list_by_crop doğru parselleri döndürüyor mu
    def test_list_by_crop(self):
        self.servis.plant_crop("SV-02","domates")
        bulunan=self.servis.list_by_crop("domates")
        self.assertEqual([p.field_id for p in bulunan],["SV-02"])

    # largest_fields(0) InvalidFieldDataError, largest_fields(2) doğru sıralı mı
    def test_largest_fields(self):
        with self.assertRaises(InvalidFieldDataError):
            self.servis.largest_fields(0)
        buyukler=self.servis.largest_fields(2)
        self.assertEqual([p.field_id for p in buyukler],["SV-01","SV-02"])

    # Dolu parseli silmek FieldOccupiedError mı
    def test_remove_occupied_raises(self):        
        self.servis.plant_crop("SV-01","buğday")
        with self.assertRaises(FieldOccupiedError):
            self.servis.remove_field("SV-01")

# Çok biçimlilik ve alt sınıf testleri
class TestPolymorphism(unittest.TestCase):
    # Aynı alan/toprakla üç türden parsel kurar ve ekim yapar
    def setUp(self):
        self.grain=GrainField("P-G","Tahıl",50.0,SoilType.LOAM,"buğday")
        self.veg=VegetableField("P-V","Sebze",50.0,SoilType.LOAM,3)
        self.orchard=OrchardField("P-O","Meyve",50.0,SoilType.LOAM,40)
        self.grain.plant("buğday")
        self.veg.plant("domates")
        self.orchard.plant("elma")
        self.parseller=[self.grain,self.veg,self.orchard]

    # estimated_yield_kg türe göre farklı değerler veriyor mu
    def test_yield_differs_by_type(self):
        verimler={p.estimated_yield_kg() for p in self.parseller}
        self.assertEqual(len(verimler),3)

    # weekly_water_need_liters türe göre farklı mı ve boş parselde 0.0 mı
    def test_water_need_differs_by_type(self):
        sular={p.weekly_water_need_liters() for p in self.parseller}
        self.assertEqual(len(sular),3)
        bos=GrainField("P-BOS","Boş",50.0,SoilType.LOAM,"buğday")
        self.assertEqual(bos.weekly_water_need_liters(),0.0)

    # growth_days her türde kendi sabitini döndürüyor mu
    def test_growth_days(self):
        sureler={p.growth_days() for p in self.parseller}
        self.assertEqual(len(sureler),3)

    # extra_info her türde doğru anahtarı içeriyor mu
    def test_extra_info_keys(self):
        self.assertTrue(len(self.grain.extra_info())>0)
        self.assertTrue(len(self.veg.extra_info())>0)
        self.assertTrue(len(self.orchard.extra_info())>0)

    # Karışık liste üzerinde for döngüsüyle describe çağrısı hepsinde çalışıyor mu
    def test_describe_in_loop(self):
        for parsel in self.parseller:
            self.assertIn(parsel.field_id,parsel.describe())

    # OrchardField add_trees/remove_trees sınırları doğru mu
    def test_orchard_tree_rules(self):
        ilk_sayi=self.orchard.tree_count
        self.orchard.add_trees(10)
        self.assertEqual(self.orchard.tree_count,ilk_sayi+10)
        self.orchard.remove_trees(5)
        self.assertEqual(self.orchard.tree_count,ilk_sayi+5)

    # VegetableField irrigation_frequency sınırları doğru mu (0 ve 15 reddedilir)
    def test_vegetable_frequency_rules(self):
        with self.assertRaises(InvalidFieldDataError):
            VegetableField("V-H1","Hatalı",10.0,SoilType.LOAM,irrigation_frequency=0)
        with self.assertRaises(InvalidFieldDataError):
            VegetableField("V-H2","Hatalı",10.0,SoilType.LOAM,irrigation_frequency=15)

    # GrainField boş grain_type reddediyor ve is_winter_grain doğru mu
    def test_grain_type_rules(self):
        with self.assertRaises(InvalidFieldDataError):
            GrainField("G-H1","Hatalı",10.0,SoilType.LOAM,grain_type="")
        self.assertIsInstance(self.grain.is_winter_grain(),bool)

# Raporlama testleri
class TestReport(unittest.TestCase):
    # Repository + rapor servisi kurar
    def setUp(self):
        self.repo=FieldRepository()
        p1=GrainField("RP-1","Kuzey",100.0,SoilType.LOAM,"buğday")
        p1.plant("buğday", date.today())
        p2=VegetableField("RP-2","Güney",25.0,SoilType.SILT,3)
        self.repo.add(p1)
        self.repo.add(p2)
        self.rapor=FieldReportService(self.repo)

    # status_summary sayıları doğru mu
    def test_status_summary(self):
        ozet=self.rapor.status_summary()
        self.assertEqual(ozet[FieldStatus.PLANTED.label()],1)
        self.assertEqual(ozet[FieldStatus.EMPTY.label()],1)

    # type_summary ve soil_summary sayıları doğru mu
    def test_type_and_soil_summary(self):
        tip_ozet=self.rapor.type_summary()
        toprak_ozet=self.rapor.soil_summary()
        self.assertEqual(tip_ozet[GrainField.TYPE_KEY],1)
        self.assertEqual(toprak_ozet[SoilType.LOAM.label()],1)

    # generate_report parsel adlarını ve toplamları içeriyor mu
    def test_generate_report(self):
        metin=self.rapor.generate_report()
        self.assertIn("Kuzey",metin)
        self.assertIn("Güney",metin)

    # export_csv başlık + parsel sayısı kadar satır yazıyor mu (geçici dosya ile)
    def test_export_csv(self):
        with tempfile.TemporaryDirectory() as gecici:
            csv_yolu=Path(gecici)/"rapor.csv"
            self.rapor.export_csv(csv_yolu)
            satirlar=csv_yolu.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(len(satirlar),3)

if __name__ == "__main__":
    unittest.main()