from modüller.modül1.fields import GrainField
from modüller.modül1.repository import FieldRepository
from modüller.modül1.exceptions import DuplicateFieldError, FieldNotFoundError, InvalidFieldDataError

g = GrainField("G-1", "Kuzey", 100, "loam", "buğday")
repo = FieldRepository([g])
print(repo.count(), repo.exists("G-1"), repo.exists("X"), repo.get_by_id("G-1") is g, repo.find_by_id("X"))
for deneme in (lambda: repo.add(g), lambda: repo.add("metin"), lambda: repo.get_by_id("X"), lambda: repo.remove("X")):
    try:
        deneme()
        print("HATA: reddedilmedi")
    except (DuplicateFieldError, FieldNotFoundError, InvalidFieldDataError) as hata:
        print(type(hata).__name__)
print(repo.remove("G-1") is g, repo.count())