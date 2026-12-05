import os
import tempfile
from modüller.modül1.base import FieldStatus
from modüller.modül1.fields import GrainField, VegetableField, OrchardField
from modüller.modül1.repository import FieldRepository
from modüller.modül1.exceptions import DuplicateFieldError, FieldNotFoundError, InvalidFieldDataError


def idler(liste):
    return [f.field_id for f in liste]


g = GrainField("G-1", "Kuzey", 100, "loam", "buğday")
v = VegetableField("V-1", "Dere", 15.5, "silt", 3)
o = OrchardField("O-1", "Elma", 40, "clay", 300)
g.plant("Buğday")

repo = FieldRepository([g, v])
repo.add(o)
print(len(repo), repo.count(), "G-1" in repo, "X" in repo, repo.exists("V-1"))
print(idler(repo))
print(repo.get_by_id("O-1") is o, repo.find_by_id("YOK"))
liste = repo.get_all()
liste.clear()
print(len(repo))

for ad, deneme in (("mükerrer", lambda: repo.add(o)), ("yok get", lambda: repo.get_by_id("YOK")),
                   ("yok sil", lambda: repo.remove("YOK")), ("metin ekle", lambda: repo.add("metin"))):
    try:
        deneme()
        print("HATA: reddedilmedi", ad)
    except (DuplicateFieldError, FieldNotFoundError, InvalidFieldDataError) as hata:
        print(ad, "->", type(hata).__name__)

print(idler(repo.filter_by_status("planted")), idler(repo.filter_by_status(FieldStatus.EMPTY)))
print(idler(repo.filter_by_soil_type("loam")), idler(repo.filter_by_soil_type("clay")))
print(idler(repo.filter_by_crop(" BUĞDAY ")), idler(repo.filter_by_crop("elma")))
print(idler(repo.filter_by_type(GrainField)), idler(repo.filter_by_min_area(50)), idler(repo.filter_by_min_area(40)))
try:
    repo.filter_by_status("uçuyor")
except InvalidFieldDataError as hata:
    print("durum:", hata)

print(repo.remove("V-1") is v, len(repo))
print({anahtar: idler(grup) for anahtar, grup in FieldRepository.group_by(repo, lambda f: f.TYPE_KEY).items()})

kayit = {"grain": GrainField, "vegetable": VegetableField, "orchard": OrchardField}
with tempfile.TemporaryDirectory() as klasor:
    yol = os.path.join(klasor, "parseller.json")
    repo.save_to_json(yol)
    with open(yol, encoding="utf-8") as dosya:
        print("Buğday" in dosya.read())
    yeni = FieldRepository.load_from_json(yol, kayit)
    kopya = yeni.get_by_id("G-1")
    print(len(yeni), idler(yeni), kopya == g, kopya is g, kopya.status, kopya.crop_name, kopya.planted_on == g.planted_on)
    bozuk = os.path.join(klasor, "bozuk.json")
    with open(bozuk, "w", encoding="utf-8") as dosya:
        dosya.write("{bozuk")
    try:
        FieldRepository.load_from_json(bozuk, kayit)
    except InvalidFieldDataError as hata:
        print("bozuk:", hata)
    bilinmeyen = os.path.join(klasor, "bilinmeyen.json")
    with open(bilinmeyen, "w", encoding="utf-8") as dosya:
        dosya.write('[{"type": "mars"}]')
    try:
        FieldRepository.load_from_json(bilinmeyen, kayit)
    except InvalidFieldDataError as hata:
        print("bilinmeyen:", hata)
try:
    FieldRepository.load_from_json("yok.json", kayit)
except FileNotFoundError as hata:
    print("dosya yok:", type(hata).__name__)