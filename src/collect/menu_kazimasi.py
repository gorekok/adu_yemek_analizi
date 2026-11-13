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
    
    # Sayfadaki tüm metni aralarına yeni satır koyarak çekiyoruz
    # Böylece HTML ne kadar karmaşık olursa olsun yukarıdan aşağıya temiz bir metin elde ederiz
    satirlar = soup.get_text(separator='\n', strip=True).split('\n')
    
    gunluk_menuler = {}
    aktif_tarih = None
    
    # Tarih arama deseni
    tarih_deseni = re.compile(r'\d{2}\.\d{2}\.\d{4}\s+(Pazartesi|Salı|Çarşamba|Perşembe|Cuma)', re.IGNORECASE)
    
    for satir in satirlar:
        satir = satir.strip()
        if not satir:
            continue
            
        # 1. Durum: Satır bir tarih mi?
        tarih_match = tarih_deseni.search(satir)
        if tarih_match:
            # Yeni bir tarih bulduk, aktif tarihi güncelle
            aktif_tarih = tarih_match.group(0)
            if aktif_tarih not in gunluk_menuler:
                gunluk_menuler[aktif_tarih] = []
            continue
            
        # 2. Durum: Satırda yemek bilgisi var mı? (İçinde 'cal' geçiyorsa yemektir)
        if aktif_tarih and 'cal' in satir.lower():
            # "MERCİMEK ÇORBASI - 180 cal" gibi gelen veriyi temizle
            temiz_yemek = satir.strip(' -|,\t')
            gunluk_menuler[aktif_tarih].append(temiz_yemek)
            
    # Toplanan verileri DataFrame formatına çevirme
    menuler_listesi = []
    for tarih, yemekler in gunluk_menuler.items():
        if not yemekler:
            continue
            
        satir_verisi = [tarih]
        # İlk 4 yemeği ekle
        satir_verisi.extend(yemekler[:4])
        
        # Eğer 4'ten az yemek varsa boşluklarla doldur (Sütun sayısı sabit kalmalı)
        while len(satir_verisi) < 5:
            satir_verisi.append("")
            
        menuler_listesi.append(satir_verisi)
        
    os.makedirs("data/raw", exist_ok=True)
    cikti_yolu = "data/raw/gunluk_menu.csv"
    
    if menuler_listesi:
        df = pd.DataFrame(menuler_listesi, columns=["Tarih", "Yemek_1", "Yemek_2", "Yemek_3", "Yemek_4"])
        df.to_csv(cikti_yolu, index=False, encoding="utf-8-sig")
        print(f"Gerçek menü verileri tüm günler dahil edilerek {cikti_yolu} konumuna kaydedildi.")
        print(df)
    else:
        print("Uygun menü verisi bulunamadı.")

if __name__ == "__main__":
    menu_kazandir()