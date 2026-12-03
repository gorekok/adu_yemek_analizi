# 🍽️ ADÜ Yemekhane Menü Analiz ve Veri Madenciliği Paneli

Bu proje, **Aydın Adnan Menderes Üniversitesi (ADÜ)** Sağlık Kültür ve Spor Daire Başkanlığı web sayfasında yayınlanan günlük yemek listelerini otomatik olarak kazıyan, kalıcı bir yerel arşivde biriktiren ve veri madenciliği yöntemleriyle (K-Means Kümeleme & Apriori Birliktelik Kuralları) analiz ederek etkileşimli bir web panelinde sunan uçtan uca bir veri bilimi uygulamasıdır.

---

## 🎯 Projenin Amacı ve Veri Toplama Mimarisi

- **Gerçek Zamanlı Web Kazıma (`BeautifulSoup` & `Requests`):** ADÜ resmi yemek listesi sayfasından (`adu.edu.tr/tr/yemek-listesi`) aktif ve gelecek haftanın yemek menüleri ile gerçek kalori değerleri otomatik çekilir.
- **Tekilleştirme ve Kalıcı Yerel Arşiv (`Append-Only`):** ADÜ web portalı geçmiş aylara ait menüleri saklamadığı ve harici web arşivleri (Wayback Machine) kesintili olduğu için, betik her çalıştırıldığında yeni haftaların verilerini eski kayıtları silmeden `data/gercek_menu_arsivi.csv` dosyasına kronolojik olarak ekler ve mükerrer kayıtları temizler.
- **Keşifsel Veri Analizi ve Görselleştirme:** Günlük menülerin toplam kalori dağılımları sabit ölçekli modern grafiklerle incelenir.
- **Makine Öğrenmesi & Veri Madenciliği:**
  - **K-Means Kümeleme (`scikit-learn`):** Günlük menüler kalori ve besin dengesine göre 3 farklı besin profiline ayrılır.
  - **Birliktelik Kuralı Madenciliği (`mlxtend` - Apriori):** Hangi yemeklerin bir arada sunulma olasılığının yüksek olduğu destek (support), güven (confidence) ve kaldıraç (lift) metrikleriyle hesaplanır.

---

## 📂 Proje Klasör Yapısı

```text
adu_yemek_analizi/
├── app.py                              # Dash & Bootstrap etkileşimli web arayüzü
├── README.md                           # Proje dokümantasyonu
├── AI_KULLANIM_BEYANI.md               # Yapay zeka araçları kullanım beyanı
├── data/
│   ├── gercek_menu_arsivi.csv          # Kalıcı olarak biriktirilen gerçek ADÜ menü arşivi
│   └── raw/
│       ├── gunluk_menu.csv             # Son kazımada çekilen güncel haftalık menü
│       └── veri_sozlugu.md             # Veri seti sütun açıklamaları
├── outputs/
│   ├── birliktelik_sonuclari.csv       # Apriori algoritması çıktı tablosu
│   └── kumeleme_sonuclari.csv          # K-Means kümeleme çıktı tablosu
└── src/
    ├── collect/
    │   └── menu_kazimasi.py            # Web kazıma, tekilleştirme ve arşivleme betiği
    └── analysis/
        ├── birliktelik_analizi.py      # Apriori birliktelik kuralları analizi
        └── kumeleme_analizi.py         # K-Means besin dengesi kümeleme analizi




🚀 Kurulum ve Çalıştırma Adımları
Gerekli Kütüphanelerin Kurulumu:

pip install pandas requests beautifulsoup4 scikit-learn mlxtend dash dash-bootstrap-components plotly

Güncel Verilerin Kazınması ve Arşivlenmesi:

python src/collect/menu_kazimasi.py

Veri Madenciliği Analizlerinin Çalıştırılması:

python src/analysis/birliktelik_analizi.py
python src/analysis/kumeleme_analizi.py

Web Analiz Panelinin Başlatılması:

python app.py

Tarayıcı üzerinden http://127.0.0.1:8050 adresine giderek paneli görüntüleyebilirsiniz.