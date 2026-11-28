# Modüle özel anlamlı hata sınıfları

class FieldError(Exception):
    """Parsel modülünün taban hata sınıfı."""
    pass


class InvalidFieldDataError(FieldError, ValueError):
    """Geçersiz parsel verisi (alan <= 0, boş ad, geçersiz durum vb.) girildiğinde fırlatılır."""
    pass


class FieldNotFoundError(FieldError, KeyError):
    """Aranan parsel ID'si bulunamadığında fırlatılır."""
    pass


class DuplicateFieldError(FieldError):
    """Mevcut bir field_id ile tekrar ekleme yapılmak istendiğinde fırlatılır."""
    pass


class InvalidStatusTransitionError(FieldError):
    """Geçersiz durum geçişlerinde (ör. empty -> harvest_ready) fırlatılır."""
    pass