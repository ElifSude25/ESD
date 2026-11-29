# Modülün tüm hatalarının ortak atası; mesajı Exception'a iletir
class FieldError(Exception):
    def __init__(self, message): pass


# Geçersiz parsel verisi hatası; ValueError'dan da türer; mesaj: "<field_name> geçersiz: <reason>"
class InvalidFieldDataError(FieldError, ValueError):
    def __init__(self, field_name, reason): pass


# İzin verilmeyen durum geçişi; current/target saklanır; mesaj: "<current> -> <target> geçişi yapılamaz"
class InvalidStatusTransitionError(FieldError):
    def __init__(self, current, target): pass


# Parsel bulunamadı; field_id saklanır; mesaj: "Parsel bulunamadı: <id>"
class FieldNotFoundError(FieldError):
    def __init__(self, field_id): pass


# Aynı ID'li parsel zaten kayıtlı; mesaj: "Parsel zaten kayıtlı: <id>"
class DuplicateFieldError(FieldError):
    def __init__(self, field_id): pass


# Parsel doluyken boş olması gereken işlem yapıldı; field_id ve crop_name saklanır
class FieldOccupiedError(FieldError):
    def __init__(self, field_id, crop_name): pass


# Parsel ekili değilken ekili olması gereken işlem yapıldı; field_id saklanır
class FieldEmptyError(FieldError):
    def __init__(self, field_id): pass