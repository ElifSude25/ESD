# Akıllı Tarım Yönetim Sistemi

**ESD** ekibi tarafından Nesne Yönelimli Programlama (OOP) prensipleri doğrultusunda geliştirilen **Akıllı Tarım Yönetim Sistemi**, tarım parsellerinin yönetimini, sulama planlamasını ve hasat/depo süreçlerini modüler bir mimariyle bir araya getirir.

## Ekip ve Modül Sorumlulukları

| Modül | Sorumlu Kişi | GitHub | Açıklama |
| :--- | :--- | :--- | :--- |
| **Modül 1 — Parsel Yönetimi** | Elif Sude Dursun | [@ElifSude25](https://github.com/ElifSude25) | Parsel oluşturma, alan/toprak/ürün/durum doğrulamaları, depo ve raporlama servisleri |
| **Modül 2 — Sulama Yönetimi** | Sude Eke | [@ekesudeke](https://github.com/ekesudeke) | Damla, yağmurlama ve salma sulama planları, tüketim ve maliyet hesapları |
| **Modül 3 — Hasat & Depo Yönetimi** | Refia Dilşad Kafesci | [@refiadilsad](https://github.com/refiadilsad) | Hasat kayıtları, parsel entegrasyon köprüsü (`FieldIntegrationBridge`) ve depo stok yönetimi |

## Sistem Mimarisi ve Entegrasyon Akışı

Proje kök dizinindeki `main.py` dosyası, mevcut modül dosyalarını değiştirmeden `sys.path` ve `importlib.util` aracılığıyla dinamik olarak yükleyerek uçtan uca akışı yönetir:

1. **Parsel Yönetimi:** Örnek parsel verileri yüklenir, geçersiz kayıtlar hatalarıyla birlikte ayıklanır, uygun parsellere ürün ekimi yapılır ve sulanabilirlik kapısı (`ensure_irrigable`) test edilir.
2. **Sulama Yönetimi:** Sulanabilir parseller için damla, yağmurlama ve salma sulama planları oluşturulur; plan durumları güncellenir, toplam su tüketimi (litre ve m³ cinsinden) hesaplanır ve sulama modülünün ana senaryosu çalıştırılır.
3. **Hasat & Depo Yönetimi:** Hasada hazır hale getirilen parseller için hasat çıktısı alınır ve `Modül 3` içindeki `FieldIntegrationBridge` ile hasat kayıtları oluşturulup depoya yerleştirilerek brüt/net ağırlık ve kalite dağılımı özetlenir.
4. **Genel Raporlama:** Akış sonunda güncel parsel durumu, toplam alan ve tahmini verim raporu üretilir.

## Çalıştırma

Harici bir `pip` kütüphanesi gerekmez; standart Python ile çalışır:

```bash
python main.py

## Proje Dizin Yapısı

```text
akıllı-tarım-yönetim-sistemi/
├── Modül 1/
│   ├── modüller/
│   ├── tests/
│   └── main.py
├── Modül 2/
│   ├── app/
│   ├── main/
│   └── tests/
├── Modül 3/
│   ├── modul_3/
│   ├── test/
│   └── main.py
├── Modül 4/
└── main.py