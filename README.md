# 🍽️ ADÜ Yemekhane Menü Analiz Paneli

Aydın Adnan Menderes Üniversitesi (ADÜ) yemekhane menülerinin veri madenciliği teknikleriyle incelenmesi, besin dengesinin analiz edilmesi ve yemek birliktelik kurallarının çıkarılması amacıyla geliştirilmiş modern, etkileşimli bir veri analitiği panosudur.

## 🚀 Proje Özeti ve Özellikler

Bu proje, ham HTML verisini anlamlı akademik içgörülere dönüştüren uçtan uca bir veri bilimi boru hattı (pipeline) içerir:

*   **🤖 Dinamik Web Kazıma (Web Scraping):** ADÜ SKS sayfasındaki karmaşık HTML yapısını çözümleyerek güncel haftalık menüleri otomatik ve hatasız olarak çeker.
*   **📈 Besin Kümeleme Analizi (K-Means):** Menüleri içerdikleri kalori ve protein değerlerine göre makine öğrenmesi (K-Means) algoritmaları kullanarak düşük/orta/yüksek proteinli kümeler halinde sınıflandırır ve dağılımlarını görselleştirir.
*   **🛒 Birliktelik Kuralı Madenciliği (Apriori):** "Hangi çorba çıktığında yanında hangi ana yemek çıkma ihtimali daha yüksektir?" sorusunu Apriori algoritmasıyla yanıtlar. Karmaşık istatistiksel sonuçları herkesin okuyabileceği "İnsan Diline" çevrilmiş, anlaşılır tablolarla sunar.
*   **💻 Modern Pano (Dashboard) Arayüzü:** Dash ve Bootstrap (DBC) kullanılarak tasarlanan arayüz; şık kart yapıları, etkileşimli Plotly grafikleri ve kullanıcı dostu tasarımıyla profesyonel bir SaaS paneli deneyimi sunar.

## 🛠️ Kullanılan Teknolojiler

*   **Dil:** Python
*   **Veri Toplama:** BeautifulSoup4, Requests
*   **Veri İşleme ve Madencilik:** Pandas, Scikit-Learn (K-Means), Mlxtend (Apriori)
*   **Görselleştirme ve Arayüz:** Plotly, Dash, Dash Bootstrap Components (DBC)

## 📂 Proje Dizin Yapısı

```text
adu_yemek_analizi/
├── data/
│   └── raw/                   # Web sitesinden kazınan ham menü verileri (gunluk_menu.csv)
├── outputs/                   # Analiz algoritmalarından çıkan işlenmiş sonuçlar
├── src/
│   ├── collect/
│   │   └── menu_kazimasi.py   # Menü çekme ve veri temizleme betiği
│   └── analysis/              # K-Means ve Birliktelik analizi kodları
├── app.py                     # Modern Dash pano (Dashboard) uygulaması
├── AI_KULLANIM_BEYANI.md      # Üretken yapay zeka kullanım şeffaflık beyanı
└── README.md                  # Proje dokümantasyonu

⚙️ Kurulum ve Çalıştırma
1. Verileri Çekmek İçin (Kazıma Adımı):
Projeyi indirdikten sonra güncel ADÜ menüsünü çekmek için terminalde şu komutu çalıştırın:

Bash
python src/collect/menu_kazimasi.py

2. Paneli Çalıştırmak İçin:
Veriler hazırlandıktan sonra görsel analiz panelini başlatmak için:

Bash
python app.py

Panel çalıştıktan sonra tarayıcınızda http://127.0.0.1:8050 adresine giderek arayüzü görüntüleyebilirsiniz.

Geliştirici: Emir Görkem Yüksel | Yapay Zekâ Operatörlüğü Akademik Projesi