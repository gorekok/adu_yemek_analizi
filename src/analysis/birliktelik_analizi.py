import pandas as pd
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules
import os
import re

def menu_birliktelik_analizi():
    dosya_yolu = "data/gercek_menu_arsivi.csv"
    
    if not os.path.exists(dosya_yolu):
        print(f"Hata: {dosya_yolu} bulunamadı! Lütfen önce veri kazıma adımını çalıştırın.")
        return
        
    print("Gerçek menü arşivi okunuyor ve birliktelik analizi hazırlanıyor...")
    df = pd.read_csv(dosya_yolu)
    
    yemek_sutunlari = [col for col in df.columns if 'Yemek' in col]
    
    sepetler = []
    for _, row in df.iterrows():
        sepet = []
        for col in yemek_sutunlari:
            if pd.notna(row[col]) and str(row[col]).strip() != "":
                # "- 180 cal" kısmını temizleyip sadece yemek adını standart formatta al
                temiz_ad = re.sub(r'\s*-\s*\d+\s*cal.*', '', str(row[col]), flags=re.IGNORECASE).strip().title()
                if temiz_ad:
                    sepet.append(temiz_ad)
        if sepet:
            sepetler.append(sepet)
            
    print(f"Toplam analiz edilen gerçek menü (sepet) sayısı: {len(sepetler)}")
    
    te = TransactionEncoder()
    te_ary = te.fit(sepetler).transform(sepetler)
    df_trans = pd.DataFrame(te_ary, columns=te.columns_)
    
    frequent_itemsets = apriori(df_trans, min_support=0.05, use_colnames=True)
    
    if frequent_itemsets.empty:
        print("Uyarı: Sık tekrar eden öğe bulunamadı.")
        return
        
    kurallar = association_rules(frequent_itemsets, metric="confidence", min_threshold=0.2)
    
    print("\n--- Gerçek Verilerden Elde Edilen Birliktelik Kuralları ---")
    if not kurallar.empty:
        print(kurallar[['antecedents', 'consequents', 'support', 'confidence', 'lift']].head(10))
        
        os.makedirs("outputs", exist_ok=True)
        cikti_yolu = "outputs/birliktelik_sonuclari.csv"
        kurallar.to_csv(cikti_yolu, index=False)
        print(f"\nGerçek birliktelik analizi sonuçları {cikti_yolu} konumuna kaydedildi!")
    else:
        print("Yeterli güven eşiğinde kural üretilemedi.")

if __name__ == "__main__":
    menu_birliktelik_analizi()