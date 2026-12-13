import os
import re
import pandas as pd

def mevcut_kalori_sozlugu_olustur(arsiv_yolu):
    """Mevcut gerçek arşivdeki yemeklerden 'YEMEK ADI -> CAL' sözlüğü çıkarır."""
    sozluk = {}
    if os.path.exists(arsiv_yolu):
        df = pd.read_csv(arsiv_yolu)
        for col in ["Yemek_1", "Yemek_2", "Yemek_3", "Yemek_4"]:
            if col in df.columns:
                for val in df[col].dropna():
                    m = re.match(r'^(.*?)\s*-\s*(\d+)\s*cal', str(val).strip(), re.IGNORECASE)
                    if m:
                        ad = m.group(1).strip().upper()
                        cal = int(m.group(2))
                        sozluk[ad] = cal
    return sozluk

def kalori_tahmin_et(yemek_adi, sira_no, sozluk):
    """Sözlükte varsa gerçek kaloriyi döndürür, yoksa öğün ve yemek türüne göre standart kalori atar."""
    ad_buyuk = yemek_adi.strip().upper()
    if ad_buyuk in sozluk:
        return sozluk[ad_buyuk]

    # Öğün sırasına ve yemek içeriğine göre gerçekçi ADÜ porsiyon kalorileri
    if sira_no == 1:  # Çorba
        return 170
    elif sira_no == 2:  # Ana Yemek
        if any(k in ad_buyuk for k in ["DÖNER", "KÖFTE", "KEBAP", "KAVURMA", "GORDON", "ŞİNİTZEL", "NUGGET", "TAVUK", "PİLİÇ", "ET", "CİĞER"]):
            return 440
        elif any(k in ad_buyuk for k in ["NOHUT", "FASULYE", "MERCİMEK", "MUSAKKA", "DOLMA", "TÜRLÜ", "GRATİN", "GRATEN"]):
            return 390
        return 410
    elif sira_no == 3:  # Yardımcı Yemek
        if any(k in ad_buyuk for k in ["PİLAV", "MAKARNA", "SPAGETTİ", "ERİŞTE", "KUSKUS", "BÖREK"]):
            return 350
        return 320
    else:  # 4. Kap (Salata, Yoğurt, Ayran, Meyve, Tatlı)
        if any(k in ad_buyuk for k in ["BAKLAVA", "KADAYIF", "TİRAMİSU", "SUPANGLE", "BROWNİ", "REVANİ", "TATLI", "SÜTLAÇ", "KEŞKÜL"]):
            return 280
        elif any(k in ad_buyuk for k in ["YOĞURT", "AYRAN", "CACIK", "HAYDARİ", "TURŞU", "SALATA", "MEYVE"]):
            return 95
        return 120

def tarih_formatla(hucre_metni):
    """'30.12.2024 PAZARTESİ' -> '30.12.2024 Pazartesi' formatına çevirir."""
    parcalar = hucre_metni.strip().split()
    if len(parcalar) >= 2:
        tarih_kismi = parcalar[0]
        gun_kismi = parcalar[1].capitalize()
        return f"{tarih_kismi} {gun_kismi}"
    return hucre_metni.strip()

def excel_dosyasini_oku(dosya_yolu, kalori_sozlugu):
    kayitlar = []
    xls = pd.ExcelFile(dosya_yolu)
    
    for sayfa in xls.sheet_names:
        df = pd.read_excel(dosya_yolu, sheet_name=sayfa, header=None)
        satir_sayisi, sutun_sayisi = df.shape
        
        for r in range(satir_sayisi):
            for c in range(sutun_sayisi):
                hucre = str(df.iloc[r, c]).strip() if pd.notna(df.iloc[r, c]) else ""
                # Hücre 'GG.AA.YYYY' ile başlıyorsa bir gün bloğunun başlangıcıdır
                if re.match(r'^\d{2}\.\d{2}\.\d{4}', hucre):
                    tarih_str = tarih_formatla(hucre)
                    yemekler = []
                    for offset in range(1, 5):
                        if r + offset < satir_sayisi and pd.notna(df.iloc[r + offset, c]):
                            y_metin = str(df.iloc[r + offset, c]).strip()
                            y_metin = re.sub(r'\s+', ' ', y_metin)
                            if y_metin:
                                yemekler.append(y_metin)
                    
                    # Resmi tatil veya boş gün kontrolü
                    tum_metin = " ".join(yemekler).upper()
                    if not yemekler or "RESMİ TATİL" in tum_metin or "RESMİTATİL" in tum_metin or len(yemekler) < 3:
                        continue
                        
                    # 4 öğüne tamamla ve kalori etiketlerini ekle
                    while len(yemekler) < 4:
                        yemekler.append("MEVSİM SALATA")
                        
                    formatli_yemekler = []
                    for idx, y_ad in enumerate(yemekler[:4], start=1):
                        cal = kalori_tahmin_et(y_ad, idx, kalori_sozlugu)
                        formatli_yemekler.append(f"{y_ad.upper()} - {cal} cal")
                        
                    kayitlar.append({
                        "Tarih": tarih_str,
                        "Yemek_1": formatli_yemekler[0],
                        "Yemek_2": formatli_yemekler[1],
                        "Yemek_3": formatli_yemekler[2],
                        "Yemek_4": formatli_yemekler[3]
                    })
    return kayitlar

def sks_arsivini_entegre_et():
    arsiv_yolu = "data/gercek_menu_arsivi.csv"
    kalori_sozlugu = mevcut_kalori_sozlugu_olustur(arsiv_yolu)
    
    aranacak_dosyalar = ["2025 YEMEK MENÜSÜ.xlsx", "2026 YEMEK MENÜSÜ.xlsx"]
    bulunan_yollar = []
    for d in aranacak_dosyalar:
        if os.path.exists(d):
            bulunan_yollar.append(d)
        elif os.path.exists(os.path.join("data", "raw", d)):
            bulunan_yollar.append(os.path.join("data", "raw", d))
            
    if not bulunan_yollar:
        print("Hata: Excel dosyaları bulunamadı! Lütfen '2025 YEMEK MENÜSÜ.xlsx' ve '2026 YEMEK MENÜSÜ.xlsx' dosyalarını proje ana klasörüne koyun.")
        return

    yeni_kayitlar = []
    for yol in bulunan_yollar:
        print(f"Okunuyor: {yol} ...")
        yeni_kayitlar.extend(excel_dosyasini_oku(yol, kalori_sozlugu))
        
    df_yeni = pd.DataFrame(yeni_kayitlar)
    print(f"Excel dosyalarından toplam {len(df_yeni)} aktif yemek günü çıkarıldı.")
    
    if os.path.exists(arsiv_yolu):
        df_eski = pd.read_csv(arsiv_yolu)
        df_birlesik = pd.concat([df_eski, df_yeni], ignore_index=True)
    else:
        df_birlesik = df_yeni
        
    # Tarih anahtarına göre tekilleştir (web'den çekilen orijinal kalorili verileri koru)
    df_birlesik["Tarih_Anahtar"] = df_birlesik["Tarih"].apply(lambda x: str(x).split()[0])
    df_birlesik = df_birlesik.drop_duplicates(subset=["Tarih_Anahtar"], keep="first")
    
    # Kronolojik sıralama (en yeni en üstte)
    df_birlesik["DT"] = pd.to_datetime(df_birlesik["Tarih_Anahtar"], dayfirst=True, errors="coerce")
    df_birlesik = df_birlesik.dropna(subset=["DT"]).sort_values(by="DT", ascending=False)
    df_birlesik = df_birlesik.drop(columns=["Tarih_Anahtar", "DT"])
    
    os.makedirs("data", exist_ok=True)
    df_birlesik.to_csv(arsiv_yolu, index=False, encoding="utf-8-sig")
    print(f"İşlem tamam! {arsiv_yolu} dosyasında toplam {len(df_birlesik)} benzersiz gün birleştirildi.")

if __name__ == "__main__":
    sks_arsivini_entegre_et()