# Modülün tüm hatalarının ortak atası; mesajı Exception'a iletir
class FieldError(Exception):
    #Mesajı üst sınıfa iletir.
    def __init__(self, message):
        super().__init__(message)

# Geçersiz parsel verisi hatası; ValueError'dan da türer; mesaj: "<field_name> geçersiz: <reason>"
class InvalidFieldDataError(FieldError, ValueError):
    #Alan adını ve nedeni saklayıp mesajı oluşturur.
    def __init__(self, field_name, reason):
        self.field_name=field_name
        self.reason=reason
        super().__init__(f"{field_name} geçersiz: {reason}")

# İzin verilmeyen durum geçişi; current/target saklanır; mesaj: "<current> -> <target> geçişi yapılamaz"
class InvalidStatusTransitionError(FieldError):
    #Mevcut ve hedef durumu saklayıp mesajı oluşturur.
    def __init__(self, current, target):
        self.current=current
        self.target=target
        eski=getattr(current,"value",current)
        yeni=getattr(target,"value",target)
        super().__init__(f"{eski} -> {yeni} geçişi yapılamaz")

# Parsel bulunamadı; field_id saklanır; mesaj: "Parsel bulunamadı: <id>"
class FieldNotFoundError(FieldError):
    #Parsel ID'sini saklayıp mesajı oluşturur.
    def __init__(self, field_id):
        self.field_id=field_id
        super().__init__(f"Parsel bulunamadı: {field_id}")

# Aynı ID'li parsel zaten kayıtlı; mesaj: "Parsel zaten kayıtlı: <id>"
class DuplicateFieldError(FieldError):
    #Parsel ID'sini saklayıp mesajı oluşturur.
    def __init__(self, field_id):
        self.field_id=field_id
        super().__init__(f"Parsel zaten kayıtlı: {field_id}")

# Parsel doluyken boş olması gereken işlem yapıldı; field_id ve crop_name saklanır
class FieldOccupiedError(FieldError):
    #Parsel ID'sini ve ekili ürünü saklayıp mesajı oluşturur.
    def __init__(self, field_id, crop_name):
        self.field_id=field_id
        self.crop_name=crop_name
        super().__init__(f"Parsel dolu, {field_id} üzerinde zaten {crop_name} ekili.")

# Parsel ekili değilken ekili olması gereken işlem yapıldı; field_id saklanır
class FieldEmptyError(FieldError):
    #Parsel ID'sini saklayıp mesajı oluşturur.
    def __init__(self, field_id):
        self.field_id=field_id
        super().__init__(f"Parsel boşken ekili işlem yapılamaz: {field_id}")