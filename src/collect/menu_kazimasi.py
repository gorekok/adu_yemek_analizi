import os
import requests
from bs4 import BeautifulSoup
import pandas as pd
import re

def menu_kazandir():
    print("ADÜ Yemek Listesi web sitesinden güncel menüler kazınıyor...")
    url = "https://www.adu.edu.tr/tr/yemek-listesi"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except Exception as e:
        print(f"Bağlantı hatası: {e}")
        return
    
    soup = BeautifulSoup(response.text, 'html.parser')
    satirlar = soup.get_text(separator='\n', strip=True).split('\n')
    
    gunluk_menuler = {}
    aktif_tarih = None
    
    # Sadece ana listedeki arada BOŞLUK olan tarihleri yakalar (Sol kutudaki tireli '04.12.2026-Cuma' formatını atlar)
    tarih_deseni = re.compile(r'^(\d{2}\.\d{2}\.\d{4})\s+(Pazartesi|Salı|Çarşamba|Perşembe|Cuma)$', re.IGNORECASE)
    
    for satir in satirlar:
        satir = satir.strip()
        if not satir:
            continue
            
        tarih_match = tarih_deseni.match(satir)
        if tarih_match:
            aktif_tarih = f"{tarih_match.group(1)} {tarih_match.group(2).capitalize()}"
            if aktif_tarih not in gunluk_menuler:
                gunluk_menuler[aktif_tarih] = []
            continue
            
        if aktif_tarih and 'cal' in satir.lower() and len(gunluk_menuler[aktif_tarih]) < 4:
            temiz_yemek = satir.strip(' -|,\t')
            if temiz_yemek not in gunluk_menuler[aktif_tarih]:
                gunluk_menuler[aktif_tarih].append(temiz_yemek)
            
    menuler_listesi = []
    for tarih, yemekler in gunluk_menuler.items():
        if not yemekler:
            continue
        satir_verisi = [tarih]
        satir_verisi.extend(yemekler[:4])
        while len(satir_verisi) < 5:
            satir_verisi.append("")
        menuler_listesi.append(satir_verisi)
        
    os.makedirs("data/raw", exist_ok=True)
    cikti_yolu = "data/raw/gunluk_menu.csv"
    arsiv_yolu = "data/gercek_menu_arsivi.csv"
    
    if menuler_listesi:
        df_yeni = pd.DataFrame(menuler_listesi, columns=["Tarih", "Yemek_1", "Yemek_2", "Yemek_3", "Yemek_4"])
        df_yeni["Siralama_Tarihi"] = pd.to_datetime(df_yeni["Tarih"].apply(lambda x: x.split()[0]), dayfirst=True)
        df_yeni = df_yeni.sort_values(by="Siralama_Tarihi").drop(columns=["Siralama_Tarihi"])
        
        df_yeni.to_csv(cikti_yolu, index=False, encoding="utf-8-sig")
        print(f"Güncel menüler (tekrarsız) kaydedildi ({len(df_yeni)} gün).")
        
        if os.path.exists(arsiv_yolu):
            df_eski_arsiv = pd.read_csv(arsiv_yolu)
            df_birlesik = pd.concat([df_eski_arsiv, df_yeni], ignore_index=True)
            df_birlesik = df_birlesik.drop_duplicates(subset=["Tarih"], keep="last")
        else:
            df_birlesik = df_yeni.copy()
            
        df_birlesik["Siralama_Tarihi"] = pd.to_datetime(df_birlesik["Tarih"].apply(lambda x: x.split()[0]), dayfirst=True)
        df_birlesik = df_birlesik.sort_values(by="Siralama_Tarihi", ascending=False).drop(columns=["Siralama_Tarihi"])
        df_birlesik.to_csv(arsiv_yolu, index=False, encoding="utf-8-sig")
        print(f"Kalıcı arşiv güncellendi. Toplam gün: {len(df_birlesik)}")
        print(df_yeni)
    else:
        print("Uygun menü verisi bulunamadı.")

if __name__ == "__main__":
    menu_kazandir()