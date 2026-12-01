# Modülün tüm hatalarının ortak atası; mesajı Exception'a iletir
class FieldError(Exception):
    def __init__(self, message):
        super().__init__(message)


# Geçersiz parsel verisi hatası; ValueError'dan da türer; mesaj: "<field_name> geçersiz: <reason>"
class InvalidFieldDataError(FieldError, ValueError):
    def __init__(self, field_name, reason):
        def __init__(self, field_name, reason):
            self.field_name=field_name
            self.reason=reason
            super().__init__(f"{field_name} geçersiz:{reason}")


# İzin verilmeyen durum geçişi; current/target saklanır; mesaj: "<current> -> <target> geçişi yapılamaz"
class InvalidStatusTransitionError(FieldError):
    def __init__(self, current, target):
        def __init__(self, current, target):
            self.current=current
            self.target=target
            super().__init__(f"{current}->{target} geçişi yapılamaz")


# Parsel bulunamadı; field_id saklanır; mesaj: "Parsel bulunamadı: <id>"
class FieldNotFoundError(FieldError):
    def __init__(self, field_id):
        def __init__(self, field_id):
            self.field_id=field_id
            super().__init__(f"Parsel bulunamadı:{field_id}")


# Aynı ID'li parsel zaten kayıtlı; mesaj: "Parsel zaten kayıtlı: <id>"
class DuplicateFieldError(FieldError):
    def __init__(self, field_id):
        def __init__(self, field_id):
            self.field_id=field_id
            super().__init__(f"Parsel zaten kayıtlı:{field_id}")


# Parsel doluyken boş olması gereken işlem yapıldı; field_id ve crop_name saklanır
class FieldOccupiedError(FieldError):
    def __init__(self, field_id, crop_name):
        def __init__(self, field_id, crop_name):
            self.field_id=field_id
            self.crop_name=crop_name
            super().__init__(f"Parsel dolu, {field_id} üzerinde zatem {crop_name} ekili.")


# Parsel ekili değilken ekili olması gereken işlem yapıldı; field_id saklanır
class FieldEmptyError(FieldError):
    def __init__(self, field_id):
        def __init__(self, field_id):
            self.field_id=field_id
            super().__init__(f"Parsel boşken ekili işlem yapılamaz:{field_id}")