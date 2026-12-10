import unittest


class FakeFieldGateway:
    def __init__(self, ready_fields):
        self.ready_fields = set(ready_fields)
        self.released = []

    def is_harvest_ready(self, field_id):
        return field_id in self.ready_fields

    def release_field(self, field_id):
        self.released.append(field_id)

def make_grain(**overrides):
    data = {"harvest_id": 1, "field_id": 1, "crop_name": "Wheat", "amount_kg": 1000, "quality": "high", "moisture_percent": 12}
    data.update(overrides)
    return GrainHarvest(**data)

def make_vegetable(**overrides):
    data = {"harvest_id": 2, "field_id": 2, "crop_name": "Tomato", "amount_kg": 1000, "quality": "medium", "shelf_life_days": 7}
    data.update(overrides)
    return VegetableHarvest(**data)

def make_fruit(**overrides):
    data = {"harvest_id": 3, "field_id": 3, "crop_name": "Apple", "amount_kg": 1000, "quality": "medium", "caliber_mm": 70}
    data.update(overrides)
    return FruitHarvest(**data)

class TestCreation(unittest.TestCase):
    def test_grain_stores_fields(self):
        record = make_grain()
        self.assertEqual((record.harvest_id, record.field_id, record.crop_name), (1, 1, "Wheat"))
        self.assertEqual((record.amount_kg, record.quality, record.moisture_percent), (1000, "high", 12))

    def test_vegetable_stores_shelf_life(self):
        self.assertEqual(make_vegetable(shelf_life_days=5).shelf_life_days, 5)

    def test_fruit_stores_caliber(self):
        self.assertEqual(make_fruit(caliber_mm=65).caliber_mm, 65)

    def test_default_status_is_recorded(self):
        self.assertEqual(make_grain().status, "recorded")

    def test_initial_status_can_be_given(self):
        self.assertEqual(make_grain(status="stored").status, "stored")

    def test_crop_name_is_stripped(self):
        self.assertEqual(make_grain(crop_name="  Wheat ").crop_name, "Wheat")

    def test_abstract_base_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            HarvestBase(1, 1, "Wheat", 100, "high")

    def test_subclasses_are_harvest_base(self):
        for record in (make_grain(), make_vegetable(), make_fruit()):
            self.assertIsInstance(record, HarvestBase)

    