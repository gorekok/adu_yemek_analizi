import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import os
import re

def besin_dengesi_kumeleme():
    dosya_yolu = "data/gercek_menu_arsivi.csv"
    
    if not os.path.exists(dosya_yolu):
        print(f"Hata: {dosya_yolu} bulunamadı! Lütfen önce veri kazıma adımını çalıştırın.")
        return
        
    df = pd.read_csv(dosya_yolu)
    
    def makro_tahmin(yemek_metni, kalori):
        ad = yemek_metni.lower()
        # Yüksek proteinli ana yemekler (et, tavuk, köfte, ciğer, döner)
        if any(k in ad for k in ["tavuk", "köfte", "etli", "ciğer", "döner", "kebab", "kıyma", "balık"]):
            return round(kalori * 0.065), round(kalori * 0.04)
        # Baklagiller (nohut, fasulye, mercimek)
        elif any(k in ad for k in ["nohut", "fasulye", "mercimek", "ezogelin"]):
            return round(kalori * 0.045), round(kalori * 0.12)
        # Pilav, makarna, börek, çorba
        elif any(k in ad for k in ["pilav", "makarna", "erişte", "çorba", "börek", "püre"]):
            return round(kalori * 0.022), round(kalori * 0.16)
        # Tatlı, meyve, ayran, cacık
        else:
            return round(kalori * 0.015), round(kalori * 0.14)

    toplam_kalori = []
    toplam_protein = []
    toplam_karbonhidrat = []
    
    yemek_sutunlari = [col for col in df.columns if 'Yemek' in col]
    
    for _, row in df.iterrows():
        kalori, protein, karbonhidrat = 0, 0, 0
        for col in yemek_sutunlari:
            metin = str(row[col]).strip()
            if not metin or metin == "nan":
                continue
            eslesme = re.search(r'(\d+)\s*cal', metin, re.IGNORECASE)
            cal = int(eslesme.group(1)) if eslesme else 150
            prot, karb = makro_tahmin(metin, cal)
            
            kalori += cal
            protein += prot
            karbonhidrat += karb
            
        toplam_kalori.append(kalori)
        toplam_protein.append(protein)
        toplam_karbonhidrat.append(karbonhidrat)
        
    df['Toplam_Kalori'] = toplam_kalori
    df['Toplam_Protein'] = toplam_protein
    df['Toplam_Karbonhidrat'] = toplam_karbonhidrat
    
    X = df[['Toplam_Kalori', 'Toplam_Protein', 'Toplam_Karbonhidrat']]
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    kume_sayisi = min(3, len(df))
    kmeans = KMeans(n_clusters=kume_sayisi, random_state=42, n_init=10)
    df['Besin_Kumesi'] = kmeans.fit_predict(X_scaled)
    
    os.makedirs("outputs", exist_ok=True)
    cikti_yolu = "outputs/kumeleme_sonuclari.csv"
    df.to_csv(cikti_yolu, index=False, encoding="utf-8-sig")
    print(f"Gerçek verilerle kümeleme analizi tamamlandı ve {cikti_yolu} dosyasına kaydedildi!")
    print(df[['Tarih', 'Toplam_Kalori', 'Toplam_Protein', 'Besin_Kumesi']])

if __name__ == "__main__":
    besin_dengesi_kumeleme()