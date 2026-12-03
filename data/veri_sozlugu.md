# 📖 Veri Sözlüğü (Data Dictionary)

Bu belge, projede kullanılan veri dosyalarının yapısını ve her bir sütunun teknik anlamını açıklamaktadır.

---

## 1. Ana Menü Veri Setleri (`data/gercek_menu_arsivi.csv` & `data/raw/gunluk_menu.csv`)

Aydın Adnan Menderes Üniversitesi resmi yemek listesi sayfasından kazınan ve tekilleştirilerek arşivlenen ham/temiz menü verileridir.

| Sütun Adı | Veri Tipi | Açıklama | Örnek Değer |
| :--- | :--- | :--- | :--- |
| `Tarih` | Metin (`String`) | Menünün yayınlandığı tarih ve haftanın günü (`GG.AA.YYYY Gün`) | `04.12.2026 Cuma` |
| `Yemek_1` | Metin (`String`) | Günün çorbası ve resmi kalori değeri | `MERCİMEK ÇORBASI - 180 cal` |
| `Yemek_2` | Metin (`String`) | Günün ana yemeği ve resmi kalori değeri | `ORMAN KEBABI - 340 cal` |
| `Yemek_3` | Metin (`String`) | Günün yardımcı yemeği ve resmi kalori değeri | `PİRİNÇ PİLAVI - 260 cal` |
| `Yemek_4` | Metin (`String`) | Günün salatası, tatlısı, meyvesi veya içeceği ve kalori değeri | `AYRAN - 110 cal` |

---

## 2. Kümeleme Analizi Çıktısı (`outputs/kumeleme_sonuclari.csv`)

K-Means (`k=3`) algoritması ile günlük menülerin kalori ve besin dengesi profillerine göre gruplandırıldığı veri setidir.

| Sütun Adı | Veri Tipi | Açıklama | Örnek Değer |
| :--- | :--- | :--- | :--- |
| `Toplam_Kalori` | Tam Sayı (`Integer`) | İlgili güne ait 4 öğünün resmi kalori değerlerinin toplamı (`kcal`) | `1055` |
| `Toplam_Protein` | Tam Sayı (`Integer`) | Yemek kategorisi ve kalori oranına göre hesaplanan tahmini protein miktarı (`g`) | `38` |
| `Toplam_Karbonhidrat` | Tam Sayı (`Integer`) | Yemek kategorisi ve kalori oranına göre hesaplanan tahmini karbonhidrat miktarı (`g`) | `112` |
| `Besin_Kumesi` | Tam Sayı (`Integer`) | K-Means algoritmasının atadığı besin profili küme numarası (`0`, `1` veya `2`) | `2` |

---

## 3. Birliktelik Kuralları Çıktısı (`outputs/birliktelik_sonuclari.csv`)

Apriori algoritması ile yemekler arasındaki birlikte çıkma örüntülerini gösteren kural tablosudur.

| Sütun Adı | Veri Tipi | Açıklama | Örnek Değer |
| :--- | :--- | :--- | :--- |
| `antecedents` | Metin (`String`) | Kuralın öncül (koşul) yemeği ("Eğer menüde bu varsa...") | `Ezogelin Çorbası` |
| `consequents` | Metin (`String`) | Kuralın sonuç yemeği ("...bu da menüde yer alır") | `Pirinç Pilavı` |
| `support` | Ondalık (`Float`) | İki yemeğin tüm menüler içinde birlikte görülme oranı (`0 - 1`) | `0.20` |
| `confidence` | Ondalık (`Float`) | Öncül yemek çıktığında sonuç yemeğin de çıkma olasılığı (`0 - 1`) | `0.66` |
| `lift` | Ondalık (`Float`) | İki yemeğin rastlantısal birlikteliğe kıyasla ilişki gücü (`>1` pozitif ilişki) | `2.50` |