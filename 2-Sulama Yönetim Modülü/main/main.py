from datetime import date
from app.modules.module_2.implementations import (
    DripIrrigation,
    FloodIrrigation,
    IrrigationPlanBase,
    SprinklerIrrigation,
)
from app.modules.module_2.repository import IrrigationPlanRepository


def entegrasyon_senaryosu_calistir():
    depo = IrrigationPlanRepository()

    planlar = [
        DripIrrigation("PLN-01", "PARSEL-A", 1500, date(2026, 7, 1), 50),
        SprinklerIrrigation("PLN-02", "PARSEL-B", 2800, date(2026, 7, 2), 18),
        FloodIrrigation("PLN-03", "PARSEL-A", 4500, date(2026, 7, 3), 25),
    ]

    for plan in planlar:
        depo.plan_ekle(plan)

    # Plan baslatma ve tamamlanma ornegi
    planlar[0].baslama_plani()
    planlar[0].bitirme_plani()

    # Parsel bazli toplam tuketim hesabi
    parsel_a_planlari = depo.parsele_gore_filtreleme("PARSEL-A")
    toplam_litre = sum(p.su_tuketimini_hesapla() for p in parsel_a_planlari)
    toplam_m3 = IrrigationPlanBase.litreden_metrekupe(toplam_litre)

    print("PARSEL-A plan sayisi:", len(parsel_a_planlari))
    print("PARSEL-A toplam su tuketimi (L):", toplam_litre)
    print("PARSEL-A toplam su tuketimi (m3):", toplam_m3)
    print(planlar[2].aylik_su_tuketim_raporu(7))

def main():
    #moduler arasi entegrasyon senaryosu.
    entegrasyon_senaryosu_calistir()

if __name__ == "__main__":
    main()

    