from datetime import date
from app.modules.module_2.implementations import (
    DripIrrigation,
    FloodIrrigation,
    IrrigationPlanBase,
    SprinklerIrrigation,
)
from app.modules.module_2.repository import IrrigationPlanRepository

def modulu_calistir():
    #sulama modluunu tek basina calistiran ornek senaryo.
    depo = IrrigationPlanRepository()

    plan1 = DripIrrigation("P-101", "TARLA-1", 1200, date(2026, 6, 10), 40)
    plan2 = SprinklerIrrigation("P-102", "TARLA-2", 2500, date(2026, 6, 12), 15)
    plan3 = FloodIrrigation("P-103", "TARLA-1", 4000, date(2026, 6, 15), 20)
    plan4 = DripIrrigation.yedekplan("P-104", "TARLA-3")

    for plan in (plan1, plan2, plan3):
        depo.plan_ekle(plan)
        print(plan.plan_tanimla())
        print("  Tuketim (L):", plan.su_tuketimini_hesapla())
        print("  Tuketim (m3):", IrrigationPlanBase.litreden_metrekupe(plan.su_tuketimini_hesapla()))

    print("\n--- Durum Gecisleri ---")
    plan1.baslama_plani()
    plan1.bitirme_plani()
    print("Plan 1 yeni durum:", plan1.status)

    print("\n--- Salma Sulama Kontrolleri ---")
    print(plan3.yagmurlu_gun_sulama_yapma("P-103", False))
    print("Sulama araligi (gun):", plan3.sulama_araligi_hesapla(5))
    print(plan3.parsele_gore_listele("TARLA-1", 10, 2, sira_geldi_mi=True))
    print(plan3.aylik_su_tuketim_raporu(6))

    print("\n--- Depo Sorgulari ---")
    bulunan = depo.id_ile_bulma("P-102")
    print("ID ile bulunan:", bulunan.plan_tanimla() if bulunan else None)
    print("TARLA-1 plan sayisi:", len(depo.parsele_gore_filtreleme("TARLA-1")))
    tarih_filtre = depo.tarihe_gore_filtrele(date(2026, 6, 1), date(2026, 6, 13))
    print("Tarih araligindaki plan sayisi:", len(tarih_filtre))

    silindi_mi = depo.plan_sil("P-102")
    print("P-102 silindi mi?:", silindi_mi, "| Kalan plan:", len(depo.planlar))
    print("Yedek plan tanimi:", plan4.plan_tanimla())

if __name__ == "__main__":
    modulu_calistir()

    
