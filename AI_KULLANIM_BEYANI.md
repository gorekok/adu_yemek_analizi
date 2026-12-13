Tarih: 19.10.2026  Araç: Gemini  
Amaç: Fikir üretme, proje yol haritası çıkarma ve web kazıma kodu yazdırma.   
İlgili dosya / bölüm: EK-A Konu Öneri Formu ve src/collect/menu_kazima.py.   
Çıktıyı nasıl doğruladım: Kodu VS Code terminalinde çalıştırarak başarılı bağlantı mesajını ve sitenin başlığını ekranda bizzat gördüm. 

Tarih: 22.10.2026  Araç: Gemini
Amaç: ham veriyi Pandas ile CSV'ye arşivleme kodu yazdırma ve veri sözlüğü taslağı oluşturma.
İlgili dosya / bölüm: src/collect/menu_kazima.py, data/raw/gunluk_menu.csv ve data/veri_sozlugu.md.
Çıktıyı nasıl doğruladım: Kodu VS Code terminalinde çalıştırarak başarılı kayıt mesajını gördüm ve raw klasöründe CSV dosyasının oluştuğunu teyit ettim.

Tarih: 04.11.2026  Araç: Gemini
Amaç: 3. hafta görevleri olan Pandas ile veri temizleme ve keşifsel veri analizi (EDA) betiğini yazma ve temiz veriyi outputs klasörüne kaydetme.
İlgili dosya / bölüm: src/analysis/eda_analiz.py ve outputs/temizlenmis_menu.csv.
Çıktıyı nasıl doğruladım: Kodu terminalde çalıştırarak ham verinin temizlendiğini, EDA sonuçlarının listelendiğini ve outputs altında temiz CSV dosyasının oluştuğunu bizzat teyit ettim.

Tarih: 04.11.2026  Araç: Gemini
Amaç: 4. hafta görevleri kapsamında Pandas, Matplotlib ve Seaborn kullanarak temizlenmiş verinin görselleştirilmesi (`src/analysis/gorsellestirme.py`) ve `outputs/figures/ogun_dagilimi.png` çıktısının üretilmesi.
Çıktıyı nasıl doğruladım: Kodu terminalde çalıştırarak grafik görselinin başarıyla oluştuğunu ve kaydedildiğini bizzat teyit ettim.

Tarih: 04.11.2026  Araç: Gemini
Amaç: K-Means besin dengesi kümeleme analizi yapma, sonuçları görselleştirme ve TensorFlow/Keras ile CNN model mimarisi kurma.
İlgili dosya / bölüm: src/analysis/kumeleme_analizi.py, src/analysis/kume_gorsellestir.py, src/model/cnn_model.py ve outputs/
Çıktıyı nasıl doğruladım: Kodları VS Code terminalinde çalıştırarak kümeleme CSV çıktısını, dağılım grafiğini ve CNN model katmanlarının başarıyla derlenip outputs klasörüne kaydedildiğini bizzat teyit ettim.

Tarih: 05.11.2026  Araç: Gemini
Amaç: Danışman hoca geri bildirimi doğrultusunda CNN/görüntü işleme adımının projeden çıkarılması ve kapsamın saf menü veri analitiği ile istatistiksel raporlamaya daraltılması.
İlgili dosya / bölüm: Proje kapsam revizyonu ve model temizliği.
Çıktıyı nasıl doğruladım: Gereksiz derin öğrenme kodları projeden temizlendi, yol haritası analitik odaklı olarak güncellendi.

Tarih: 13.11.2026  Araç: Gemini
Amaç: ADÜ yemek listesi HTML yapısına uygun veri kazıma mantığının güncellenmesi, Dash ve Bootstrap (DBC) kullanılarak modern, sekmeli veri analitiği panosunun (dashboard) tasarlanması ve birliktelik kuralları tablosunun kullanıcı dostu formata dönüştürülmesi.
İlgili dosya / bölüm: src/collect/menu_kazimasi.py ve app.py
Çıktıyı nasıl doğruladım: Kazıma kodunu terminalde çalıştırarak tüm haftanın menüsünün eksiksiz çekildiğini CSV üzerinden teyit ettim. Dash uygulamasını (app.py) çalıştırıp tarayıcı üzerinde görsel arayüzü, çalışan sekmeleri ve temizlenmiş Apriori tablolarını bizzat test ettim.

Tarih: 04.12.2026  Araç: Gemini
Amaç: ADÜ resmi web sitesinde geçmiş dönem arşivlerinin bulunmaması ve Wayback Machine servisinin çevrimdışı olması nedeniyle, sentetik veri setinin kaldırılarak kazınan gerçek verilerin tekilleştirilip kalıcı bir yerel arşivde (data/gercek_menu_arsivi.csv) biriktirilmesi; arayüze Ay/Hafta/Gün filtreli "Tüm Menü Verileri" sekmesi ve Türkçe sabit ölçekli kalori grafiğinin eklenmesi; Apriori birliktelik kuralları ve K-Means kümeleme analizlerinin doğrudan bu gerçek menü verileriyle yeniden çalıştırılması.
İlgili dosya / bölüm: src/collect/menu_kazimasi.py, src/analysis/birliktelik_analizi.py, src/analysis/kumeleme_analizi.py, app.py, README.md ve data/raw/veri_sozlugu.md
Çıktıyı nasıl doğruladım: Kazıma kodunu terminalde çalıştırarak yan menüdeki çift tarih kaydının elendiğini ve verilerin gercek_menu_arsivi.csv dosyasına eklendiğini kontrol ettim. Analiz betiklerini yeniden çalıştırıp Dash arayüzünü (app.py) tarayıcıda yenileyerek yeni arşiv filtrelerini, kalori bar grafiğini, K-Means dağılımını ve gerçek yemeklerden oluşan Apriori kurallarını tek tek doğruladım.

Tarih: 11.12.2026  Araç: Gemini
Amaç: Web panelinin koyu antrasit tema (Darkly) ile sarı ve zümrüt yeşili renk paletine geçirilmesi, üst başlıktaki emojinin ve gereksiz özet kartlarının kaldırılması; güncel menü tablosunun en yeniden en eskiye sıralanması; günlük kalori grafiğinin günlük 2000 kcal ihtiyacına oranla sadeleştirilmesi ve en sık çıkan yemekler ile Apriori birliktelik kuralları grafiklerinin görsel açıdan zenginleştirilmesi.

Tarih: 13.12.2026  Araç: Gemini
Amaç: ADÜ Sağlık Kültür ve Spor Daire Başkanlığı'ndan (SKS) temin edilen 2025 ve 2026 yıllarına ait 23 aylık geçmiş menü Excel dosyalarının (2025 YEMEK MENÜSÜ.xlsx, 2026 YEMEK MENÜSÜ.xlsx) ayrıştırılarak yerel arşive (data/gercek_menu_arsivi.csv) aktarılması ve mevcut menülerden çıkarılan kalori sözlüğü ile eksik kalori bilgilerinin tamamlanması; Apriori birliktelik kuralları destek eşiğinin 2 yıllık geniş veri setine göre optimize edilmesi; web paneli açılışında güncel haftalık menülerin otomatik çekilmesinin sağlanması ve arayüzün Aydın Adnan Menderes Üniversitesi kurumsal renk paleti, logosu ve modern alt bilgi (footer) düzeniyle yeniden tasarlanması.
İlgili dosya / bölüm: src/collect/sks_excel_aktar.py, src/analysis/birliktelik_analizi.py, src/analysis/kumeleme_analizi.py, app.py ve assets/adu_logo.png
Çıktıyı nasıl doğruladım: SKS aktarım betiğini ve güncellenen analiz betiklerini terminalde çalıştırarak 2025-2026 dönemine ait yüzlerce menü gününün arşive eklendiğini, önümüzdeki haftanın menülerinin web kazıma ile çekildiğini ve Apriori kurallarının çeşitlendiğini doğruladım. Dash arayüzünü başlatarak tarayıcı üzerinde ADÜ kurumsal temasını, logoyu, filtreleri ve tüm grafikleri tek tek kontrol ettim.