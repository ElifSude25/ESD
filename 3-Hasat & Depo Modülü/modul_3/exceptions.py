class HarvestError(Exception):
    def __init__(self, mesaj):
        self.mesaj = mesaj
        super().__init__(mesaj)

class DataError(HarvestError):
    pass

class StatusTransitionError(HarvestError):
    pass

class StockError(HarvestError):
    pass

class DuplicateError(HarvestError):
    pass

class NonexistentHarvestError(HarvestError):
    pass