#Ana hata sinifi
class HarvestError(Exception):
    def __init__(self, mesaj):
        self.mesaj = mesaj
        super().__init__(mesaj)

#gecersiz deger hatasi
class DataError(HarvestError, ValueError):
    pass

#Gecersiz durum gecisi
class StatusTransitionError(HarvestError, ValueError):
    pass

#Depo miktariyla iligili hatalar
class StockError(HarvestError, ValueError):
    pass

#Aybi hasat kaydinin tekrar kaydedilmeye calisilmasinin hatasi
class DuplicateError(HarvestError, ValueError):
    pass

#Kayitli olmayan hasat
class NonexistentHarvestError(HarvestError, LookupError):
    pass

#Parsel hasada hazir degil
class FieldNotReadyError(HarvestError):
    pass