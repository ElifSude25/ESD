from modüller.modül1.exceptions import (FieldError, InvalidFieldDataError, InvalidStatusTransitionError,
                                        FieldNotFoundError, DuplicateFieldError, FieldOccupiedError,
                                        FieldEmptyError)

e = InvalidFieldDataError("area_decare", "negatif olamaz")
print(e)
print(e.field_name, "|", e.reason)
print(isinstance(e, ValueError), isinstance(e, FieldError))
print(InvalidFieldDataError.__mro__)
print(InvalidStatusTransitionError("empty", "growing"))
print(FieldNotFoundError("P-009"), "|", FieldNotFoundError("P-009").field_id)
print(DuplicateFieldError("P-001"))
o = FieldOccupiedError("P-002", "buğday")
print(o, "|", o.field_id, o.crop_name)
print(FieldEmptyError("P-003"))
try:
    raise FieldNotFoundError("P-009")
except FieldError as hata:
    print("FieldError ile yakalandı:", type(hata).__name__)