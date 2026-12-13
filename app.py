import dash
import dash_bootstrap_components as dbc
from dash import dcc, html, Input, Output
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
import os
import re

# Arka planda güncel menüyü otomatik kontrol etme
try:
    from src.collect.menu_kazimasi import menu_verilerini_cek
    menu_verilerini_cek()
except Exception:
    pass

# Google Fonts (Plus Jakarta Sans) ve ADÜ Kurumsal Stil Tanımları
GOOGLE_FONTS = "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap"

app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP, GOOGLE_FONTS],
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}]
)
app.title = "Aydın Adnan Menderes Üniversitesi Yemekhane Analiz Paneli"

# ADÜ Resmi Web Sitesi Renk Paleti
ADU_LACIVERT = "#0e315c"      # Kurumsal üst menü laciverti
ADU_LACIVERT_KOYU = "#092140" # Hover ve derin gölge tonu
ADU_KIRMIZI = "#d6303c"       # "Bu Hafta" ve vurgu kırmızısı
ADU_YESIL = "#008450"         # "Değerlendirme" butonu kurumsal yeşili
ADU_GRI = "#5a6570"           # Tarih şeritleri arduvaz grisi
BG_SAYFA = "#f5f7fa"          # Ferah açık gri-beyaz arka plan
BG_KART = "#ffffff"           # Temiz beyaz kart yüzeyi
METIN_ANA = "#1e293b"         # Koyu lacivert-gri metin
METIN_ALT = "#64748b"         # İkincil açıklama metni
SINIR_RENGI = "#e2e8f0"       # İnce kart kenarlığı

# Özel CSS Efektleri (Hover, Geçiş Animasyonları, Kurumsal Tablo ve Sekmeler)
app.index_string = f'''
<!DOCTYPE html>
<html>
    <head>
        {{%metas%}}
        <title>{{%title%}}</title>
        {{%favicon%}}
        {{%css%}}
        <style>
            body {{
                font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
                background-color: {BG_SAYFA};
                color: {METIN_ANA};
                margin: 0;
                padding: 0;
            }}
            .adu-navbar {{
                background: linear-gradient(135deg, {ADU_LACIVERT} 0%, #16447a 100%);
                box-shadow: 0 4px 20px rgba(14, 49, 92, 0.18);
                border-bottom: 3px solid {ADU_KIRMIZI};
                padding: 1rem 2rem;
            }}
            .adu-brand-title {{
                font-family: 'Plus Jakarta Sans', sans-serif;
                font-weight: 800;
                font-size: 1.35rem;
                letter-spacing: -0.02em;
                color: #ffffff !important;
                margin: 0;
            }}
            .adu-brand-sub {{
                font-size: 0.78rem;
                font-weight: 500;
                color: rgba(255, 255, 255, 0.82);
                letter-spacing: 0.04em;
                text-transform: uppercase;
            }}
            .adu-card {{
                background-color: {BG_KART};
                border: 1px solid {SINIR_RENGI};
                border-radius: 12px;
                box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
                transition: transform 0.22s ease, box-shadow 0.22s ease;
            }}
            .adu-card:hover {{
                transform: translateY(-2px);
                box-shadow: 0 10px 26px rgba(14, 49, 92, 0.09);
            }}
            .nav-tabs {{
                border-bottom: 2px solid {SINIR_RENGI};
                gap: 6px;
            }}
            .nav-tabs .nav-link {{
                font-weight: 600;
                font-size: 0.95rem;
                color: {ADU_GRI};
                border: none;
                border-bottom: 3px solid transparent;
                border-radius: 8px 8px 0 0;
                padding: 0.8rem 1.35rem;
                transition: all 0.2s ease;
                background-color: transparent;
            }}
            .nav-tabs .nav-link:hover {{
                color: {ADU_LACIVERT};
                background-color: rgba(14, 49, 92, 0.05);
            }}
            .nav-tabs .nav-link.active {{
                color: {ADU_LACIVERT} !important;
                background-color: #ffffff !important;
                border-bottom: 3px solid {ADU_KIRMIZI} !important;
                font-weight: 700;
            }}
            .table thead th {{
                background-color: {ADU_LACIVERT} !important;
                color: #ffffff !important;
                font-weight: 600;
                font-size: 0.88rem;
                letter-spacing: 0.02em;
                border: none !important;
                padding: 0.85rem 1rem;
            }}
            .table tbody tr {{
                transition: background-color 0.15s ease;
            }}
            .table tbody tr:hover {{
                background-color: rgba(14, 49, 92, 0.04) !important;
            }}
            .table td {{
                vertical-align: middle;
                font-size: 0.9rem;
                padding: 0.78rem 1rem;
                border-color: {SINIR_RENGI};
            }}
            .adu-footer {{
                background-color: {ADU_LACIVERT};
                color: rgba(255, 255, 255, 0.88);
                border-top: 3px solid {ADU_KIRMIZI};
                padding: 1.5rem 2rem;
                margin-top: 3.5rem;
                font-size: 0.86rem;
            }}
        </style>
    </head>
    <body>
        {{%app_entry%}}
        <footer>
            {{%config%}}
            {{%scripts%}}
            {{%renderer%}}
        </footer>
    </body>
</html>
'''

# Veri setlerini yükleme
ham_menu_yolu = "data/raw/gunluk_menu.csv"
arsiv_menu_yolu = "data/gercek_menu_arsivi.csv"
kume_yolu = "outputs/kumeleme_sonuclari.csv"
birliktelik_yolu = "outputs/birliktelik_sonuclari.csv"

df_menu = pd.read_csv(ham_menu_yolu) if os.path.exists(ham_menu_yolu) else pd.DataFrame()
df_arsiv = pd.read_csv(arsiv_menu_yolu) if os.path.exists(arsiv_menu_yolu) else df_menu.copy()
df_kume = pd.read_csv(kume_yolu) if os.path.exists(kume_yolu) else pd.DataFrame()
df_birlik = pd.read_csv(birliktelik_yolu) if os.path.exists(birliktelik_yolu) else pd.DataFrame()

aylar_tr = {
    1: "Ocak", 2: "Şubat", 3: "Mart", 4: "Nisan", 5: "Mayıs", 6: "Haziran",
    7: "Temmuz", 8: "Ağustos", 9: "Eylül", 10: "Ekim", 11: "Kasım", 12: "Aralık"
}
gunler_tr = {
    0: "Pazartesi", 1: "Salı", 2: "Çarşamba", 3: "Perşembe", 4: "Cuma", 5: "Cumartesi", 6: "Pazar"
}

# --- ARŞİV VERİSİNİ AY / HAFTA / GÜN OLARAK HAZIRLAMA ---
if not df_arsiv.empty and "Tarih" in df_arsiv.columns:
    df_arsiv["DT"] = pd.to_datetime(df_arsiv["Tarih"].apply(lambda x: str(x).split()[0]), dayfirst=True, errors="coerce")
    df_arsiv = df_arsiv.dropna(subset=["DT"]).sort_values(by="DT", ascending=False)
    
    df_arsiv["Ay_Etiket"] = df_arsiv["DT"].apply(lambda d: f"{aylar_tr[d.month]} {d.year}")
    df_arsiv["Hafta_Etiket"] = df_arsiv["DT"].apply(lambda d: f"{(d.day - 1) // 7 + 1}. Hafta")
    df_arsiv["Gun_Etiket"] = df_arsiv["DT"].apply(lambda d: gunler_tr[d.weekday()])
    
    ay_secenekleri = [{"label": "Tüm Aylar", "value": "ALL"}] + [{"label": ay, "value": ay} for ay in df_arsiv["Ay_Etiket"].unique()]
    hafta_secenekleri = [{"label": "Tüm Haftalar", "value": "ALL"}] + [{"label": f"{i}. Hafta", "value": f"{i}. Hafta"} for i in range(1, 6)]
    gun_secenekleri = [{"label": "Tüm Günler", "value": "ALL"}] + [{"label": g, "value": g} for g in ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma"]]
else:
    ay_secenekleri, hafta_secenekleri, gun_secenekleri = [], [], []

# --- YARDIMCI HESAPLAMA FONKSİYONLARI ---
def kalori_hesapla(row):
    toplam = 0
    for i in range(1, 5):
        metin = str(row.get(f"Yemek_{i}", ""))
        eslesme = re.search(r'(\d+)\s*cal', metin, re.IGNORECASE)
        if eslesme:
            toplam += int(eslesme.group(1))
    return toplam

# --- SEKME 1: GÜNCEL MENÜ (EN YENİ EN ÜSTTE) ---
if not df_menu.empty:
    df_menu_sirali = df_menu.copy()
    if "Tarih" in df_menu_sirali.columns:
        df_menu_sirali["DT"] = pd.to_datetime(df_menu_sirali["Tarih"].apply(lambda x: str(x).split()[0]), dayfirst=True, errors="coerce")
        df_menu_sirali = df_menu_sirali.sort_values(by="DT", ascending=False).drop(columns=["DT"])
    df_menu_display = df_menu_sirali.rename(columns={
        "Tarih": "Tarih / Gün",
        "Yemek_1": "Çorba",
        "Yemek_2": "Ana Yemek",
        "Yemek_3": "Yardımcı Yemek",
        "Yemek_4": "Salata / Tatlı / İçecek"
    })
    tablo_menu = dbc.Table.from_dataframe(df_menu_display, striped=True, bordered=True, hover=True, responsive=True, className="mt-3 mb-0")
else:
    tablo_menu = dbc.Alert("Güncel menü verisi bulunamadı. Lütfen kazıma betiğini çalıştırın.", color="warning")

# --- GRAFİK 1: TEK RENKLİ GÜNLÜK KALORİ & GÜNLÜK İHTİYAÇ ORANI ---
GUNLUK_IHTIYAC_KCAL = 2000

if not df_arsiv.empty:
    df_kalori = df_arsiv.sort_values(by="DT", ascending=True).tail(15).copy()
    df_kalori["Toplam_Kalori"] = df_kalori.apply(kalori_hesapla, axis=1)
    df_kalori = df_kalori[df_kalori["Toplam_Kalori"] > 0]
    df_kalori["Tarih_TR"] = df_kalori["DT"].apply(lambda d: f"{d.day:02d} {aylar_tr[d.month]}")
    df_kalori["Ihtiyac_Yuzdesi"] = (df_kalori["Toplam_Kalori"] / GUNLUK_IHTIYAC_KCAL * 100).round(1)
    
    def menu_ozeti_olustur(row):
        yemekler = []
        etiketler = [("Yemek_1", "Çorba"), ("Yemek_2", "Ana Yemek"), ("Yemek_3", "Yardımcı"), ("Yemek_4", "Ekstra")]
        for col, etiket in etiketler:
            if col in row and pd.notna(row[col]) and str(row[col]).strip():
                yemekler.append(f"<b>{etiket}:</b> {str(row[col]).strip()}")
        return "<br>".join(yemekler) if yemekler else "Menü detayı yok"

    df_kalori["Menu_Detay"] = df_kalori.apply(menu_ozeti_olustur, axis=1)
    ort_kalori = df_kalori["Toplam_Kalori"].mean()
    ort_yuzde = ort_kalori / GUNLUK_IHTIYAC_KCAL * 100

    fig_kalori = go.Figure()
    fig_kalori.add_trace(go.Bar(
        x=df_kalori["Tarih_TR"],
        y=df_kalori["Toplam_Kalori"],
        text=df_kalori.apply(lambda r: f"{r['Toplam_Kalori']:.0f} kcal<br>(%{r['Ihtiyac_Yuzdesi']:.0f})", axis=1),
        textposition="outside",
        textfont=dict(color=METIN_ANA, size=11, family="Plus Jakarta Sans"),
        marker=dict(
            color=ADU_LACIVERT,
            line=dict(color=ADU_LACIVERT_KOYU, width=1)
        ),
        customdata=list(zip(df_kalori["Menu_Detay"], df_kalori["Ihtiyac_Yuzdesi"])),
        hovertemplate=(
            "<b>%{x}</b><br>"
            "<b>Menü Kalorisi:</b> %{y:.0f} kcal<br>"
            "<b>Günlük İhtiyaç (2000 kcal) Oranı:</b> %%{customdata[1]:.1f}<br>"
            "─────────────────────────<br>"
            "%{customdata[0]}<extra></extra>"
        )
    ))
    
    fig_kalori.add_shape(
        type="line",
        x0=-0.5, x1=len(df_kalori) - 0.5,
        y0=ort_kalori, y1=ort_kalori,
        line=dict(color=ADU_KIRMIZI, width=2.2, dash="dot")
    )
    fig_kalori.add_annotation(
        x=len(df_kalori) - 0.5,
        y=df_kalori["Toplam_Kalori"].max() * 1.28,
        text=f"<b>--- Dönem Ortalaması: {ort_kalori:.0f} kcal (Günlük 2000 kcal ihtiyacın %{ort_yuzde:.0f}'i)</b>",
        showarrow=False,
        xanchor="right",
        font=dict(color=ADU_KIRMIZI, size=12, family="Plus Jakarta Sans")
    )

    fig_kalori.update_layout(
        title=dict(text="<b>Günlük Menü Kalorisi ve Günlük İhtiyaca (2000 kcal) Oranı</b>", font=dict(color=ADU_LACIVERT, size=16, family="Plus Jakarta Sans")),
        xaxis=dict(title="", type="category", tickangle=-25, fixedrange=True, tickfont=dict(color=METIN_ANA), showgrid=False),
        yaxis=dict(
            title=dict(text="Kalori (kcal)", font=dict(color=METIN_ALT)),
            range=[0, df_kalori["Toplam_Kalori"].max() * 1.36],
            gridcolor=SINIR_RENGI,
            tickfont=dict(color=METIN_ALT),
            fixedrange=True
        ),
        plot_bgcolor=BG_KART,
        paper_bgcolor=BG_KART,
        margin=dict(t=65, b=50, l=55, r=25),
        height=430,
        showlegend=False
    )
else:
    fig_kalori = px.bar(title="Günlük kalori grafiği için veri bulunamadı.")

# --- GRAFİK 2: SADELEŞTİRİLMİŞ K-MEANS KÜMELEME GRAFİĞİ ---
if not df_kume.empty and "Besin_Kumesi" in df_kume.columns:
    kume_isimleri = {
        0: "Hafif Menü (Düşük Kalori)",
        1: "Dengeli Menü (Orta Protein)",
        2: "Yüksek Enerjili Menü (Yüksek Protein)"
    }
    df_kume_plot = df_kume.copy()
    df_kume_plot["Küme Profili"] = df_kume_plot["Besin_Kumesi"].map(kume_isimleri).fillna("Diğer")
    
    fig_kume = px.scatter(
        df_kume_plot,
        x="Toplam_Kalori",
        y="Toplam_Protein",
        color="Küme Profili",
        hover_name="Tarih" if "Tarih" in df_kume_plot.columns else None,
        labels={
            "Toplam_Kalori": "Toplam Kalori (kcal)",
            "Toplam_Protein": "Tahmini Protein (g)"
        },
        title="<b>K-Means Besin Dengesi Kümelemesi (Kalori ve Protein Dağılımı)</b>",
        color_discrete_sequence=[ADU_YESIL, ADU_LACIVERT, ADU_KIRMIZI]
    )
    fig_kume.update_traces(marker=dict(size=12, line=dict(width=1.2, color="#ffffff"), opacity=0.88))
    fig_kume.update_layout(
        title=dict(font=dict(color=ADU_LACIVERT, size=16, family="Plus Jakarta Sans")),
        plot_bgcolor=BG_KART,
        paper_bgcolor=BG_KART,
        font=dict(color=METIN_ANA, family="Plus Jakarta Sans"),
        xaxis=dict(gridcolor=SINIR_RENGI, fixedrange=True, tickfont=dict(color=METIN_ALT)),
        yaxis=dict(gridcolor=SINIR_RENGI, fixedrange=True, tickfont=dict(color=METIN_ALT)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(color=METIN_ANA)),
        margin=dict(t=75, b=50, l=55, r=25),
        height=420
    )
else:
    fig_kume = px.scatter(title="Kümeleme grafiği için veri bulunamadı.")

# --- GRAFİK 3: EN SIK ÇIKAN YEMEKLER (ADÜ RENKLERİYLE UYUMLU) ---
if not df_arsiv.empty:
    tum_yemekler = []
    for col in ["Yemek_1", "Yemek_2", "Yemek_3", "Yemek_4"]:
        if col in df_arsiv.columns:
            for val in df_arsiv[col].dropna():
                temiz = re.sub(r'\s*-\s*\d+\s*cal.*', '', str(val), flags=re.IGNORECASE).strip().title()
                if temiz:
                    tum_yemekler.append(temiz)
    en_sik = Counter(tum_yemekler).most_common(10)
    if en_sik:
        df_sik = pd.DataFrame(en_sik, columns=["Yemek", "Sayı"]).sort_values(by="Sayı", ascending=True)
        fig_siklik = go.Figure(go.Bar(
            x=df_sik["Sayı"],
            y=df_sik["Yemek"],
            orientation="h",
            text=df_sik["Sayı"].apply(lambda s: f"{s} Gün"),
            textposition="outside",
            textfont=dict(color=METIN_ANA, family="Plus Jakarta Sans"),
            marker=dict(color=ADU_YESIL, line=dict(color="#006b40", width=1))
        ))
        fig_siklik.update_layout(
            title=dict(text="<b>Arşiv Genelinde En Sık Tekrar Eden İlk 10 Yemek</b>", font=dict(color=ADU_LACIVERT, size=16, family="Plus Jakarta Sans")),
            plot_bgcolor=BG_KART,
            paper_bgcolor=BG_KART,
            xaxis=dict(title=dict(text="Çıkma Sayısı (Gün)", font=dict(color=METIN_ALT)), range=[0, df_sik["Sayı"].max() * 1.18], gridcolor=SINIR_RENGI, tickfont=dict(color=METIN_ALT), fixedrange=True),
            yaxis=dict(title="", tickfont=dict(color=METIN_ANA), fixedrange=True),
            margin=dict(t=55, b=40, l=210, r=45),
            height=390
        )
    else:
        fig_siklik = px.bar(title="Yemek sıklık verisi yok.")
else:
    fig_siklik = px.bar(title="Yemek sıklık verisi yok.")

# --- SEKME 3: BİRLİKTELİK KURALLARI TABLOSU & GRAFİĞİ ---
if not df_birlik.empty:
    def temizle_frozenset(deger):
        if isinstance(deger, str) and 'frozenset' in deger:
            return deger.replace("frozenset({'", "").replace("'})", "").replace("'", "")
        return deger

    if 'antecedents' in df_birlik.columns and 'consequents' in df_birlik.columns:
        df_birlik['antecedents'] = df_birlik['antecedents'].apply(temizle_frozenset)
        df_birlik['consequents'] = df_birlik['consequents'].apply(temizle_frozenset)
        
        df_birlik = df_birlik[
            (~df_birlik['antecedents'].str.contains(',', na=False)) & 
            (~df_birlik['consequents'].str.contains(',', na=False))
        ]
        if 'confidence' in df_birlik.columns:
            df_birlik = df_birlik.sort_values(by='confidence', ascending=False)
            
        df_birlik['cift_anahtari'] = df_birlik.apply(
            lambda x: tuple(sorted([str(x['antecedents']), str(x['consequents'])])), axis=1
        )
        df_birlik = df_birlik.drop_duplicates(subset=['cift_anahtari'], keep='first').drop(columns=['cift_anahtari'])

    df_birlik_top = df_birlik.head(10).copy()
    if not df_birlik_top.empty and {'antecedents', 'consequents', 'confidence', 'lift'}.issubset(df_birlik_top.columns):
        df_birlik_top["Kural"] = df_birlik_top["antecedents"] + " + " + df_birlik_top["consequents"]
        df_birlik_top["Güven (%)"] = (df_birlik_top["confidence"] * 100).round(1)
        df_birlik_top = df_birlik_top.sort_values(by="Güven (%)", ascending=True)

        fig_birlik = go.Figure(go.Bar(
            x=df_birlik_top["Güven (%)"],
            y=df_birlik_top["Kural"],
            orientation="h",
            text=df_birlik_top["Güven (%)"].apply(lambda x: f"%{x:.1f}"),
            textposition="outside",
            textfont=dict(color=METIN_ANA, family="Plus Jakarta Sans"),
            marker=dict(color=ADU_KIRMIZI, line=dict(color="#b5242f", width=1))
        ))
        fig_birlik.update_layout(
            title=dict(text="<b>En Güçlü Birliktelik Kuralları (Birlikte Çıkma Olasılığı %)</b>", font=dict(color=ADU_LACIVERT, size=16, family="Plus Jakarta Sans")),
            plot_bgcolor=BG_KART,
            paper_bgcolor=BG_KART,
            xaxis=dict(title=dict(text="Birlikte Çıkma Olasılığı (%)", font=dict(color=METIN_ALT)), range=[0, max(100, df_birlik_top["Güven (%)"].max() * 1.25)], gridcolor=SINIR_RENGI, tickfont=dict(color=METIN_ALT), fixedrange=True),
            yaxis=dict(title="", tickfont=dict(color=METIN_ANA), fixedrange=True),
            margin=dict(t=55, b=40, l=270, r=45),
            height=410
        )
    else:
        fig_birlik = px.bar(title="Birliktelik grafiği oluşturulamadı.")

    sutunlar_sil = ['antecedent support', 'consequent support', 'representativity', 'leverage', 'conviction', 'zhangs_metric', 'jaccard', 'certainty', 'kulczynski']
    for sutun in sutunlar_sil:
        if sutun in df_birlik.columns:
            df_birlik = df_birlik.drop(columns=[sutun])
            
    if 'antecedents' in df_birlik.columns:
        df_birlik_display = df_birlik.rename(columns={
            "antecedents": "Eğer Menüde Bu Varsa...",
            "consequents": "...Büyük İhtimalle Bu Da Çıkar",
            "support": "Genel Görülme Sıklığı",
            "confidence": "Birlikte Çıkma Olasılığı",
            "lift": "İlişki Gücü"
        })
        if 'Genel Görülme Sıklığı' in df_birlik_display.columns:
            df_birlik_display['Genel Görülme Sıklığı'] = (df_birlik_display['Genel Görülme Sıklığı'] * 100).round(1).astype(str) + ' %'
        if 'Birlikte Çıkma Olasılığı' in df_birlik_display.columns:
            df_birlik_display['Birlikte Çıkma Olasılığı'] = (df_birlik_display['Birlikte Çıkma Olasılığı'] * 100).round(1).astype(str) + ' %'
        if 'İlişki Gücü' in df_birlik_display.columns:
            df_birlik_display['İlişki Gücü'] = df_birlik_display['İlişki Gücü'].round(2)
    else:
        df_birlik_display = df_birlik
        
    tablo_birlik = dbc.Table.from_dataframe(df_birlik_display.head(15), striped=True, bordered=True, hover=True, responsive=True, className="mt-3 text-center mb-0")
else:
    fig_birlik = px.bar(title="Birliktelik verisi yok.")
    tablo_birlik = dbc.Alert("Birliktelik analizi sonuçları bulunamadı.", color="warning")

# --- KURUMSAL ÜST BAŞLIK (SOLDA BAŞLIK, SAĞDA ADÜ LOGOSU) ---
ust_baslik = html.Header(
    dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H1("Aydın Adnan Menderes Üniversitesi Yemekhane Analiz Paneli", className="adu-brand-title")
            ], md=8, className="d-flex align-items-center"),
            dbc.Col([
                html.Img(
                    src="/assets/adu_logo.png",
                    alt="Aydın Adnan Menderes Üniversitesi",
                    style={"height": "54px", "objectFit": "contain"}
                )
            ], md=4, className="d-flex align-items-center justify-content-md-end mt-2 mt-md-0")
        ])
    ], fluid=True, style={"maxWidth": "1380px"}),
    className="adu-navbar mb-4"
)

# --- SEKMELER ---
tab1_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Aktif Dönem Güncel Menü Listesi", style={"color": ADU_KIRMIZI, "fontWeight": "700"}),
        html.P("Üniversite yemek listesi sisteminden anlık olarak güncellenen haftalık menüler (en yeni tarih en üstte sıralanmıştır).", style={"color": METIN_ALT, "fontSize": "0.92rem"}),
        tablo_menu,
        html.Hr(className="my-4", style={"borderColor": SINIR_RENGI}),
        dcc.Graph(figure=fig_siklik, config={'displayModeBar': False})
    ], className="p-4"), className="mt-3 adu-card"
)

tab_arsiv_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Tüm Menü Verileri (Ay / Hafta / Gün Filtreli Arşiv)", style={"color": ADU_LACIVERT, "fontWeight": "700"}),
        html.P("2025 ve 2026 yıllarına ait tüm kampüs yemek menülerini ay, hafta veya gün bazında filtreleyerek inceleyebilirsiniz.", style={"color": METIN_ALT, "fontSize": "0.92rem"}),
        
        dbc.Row([
            dbc.Col([
                html.Label("Ay Seçiniz:", className="fw-bold mb-1", style={"color": ADU_LACIVERT, "fontSize": "0.88rem"}),
                dcc.Dropdown(id="filtre-ay", options=ay_secenekleri, value="ALL", clearable=False)
            ], md=4, className="mb-2"),
            dbc.Col([
                html.Label("Hafta Seçiniz:", className="fw-bold mb-1", style={"color": ADU_LACIVERT, "fontSize": "0.88rem"}),
                dcc.Dropdown(id="filtre-hafta", options=hafta_secenekleri, value="ALL", clearable=False)
            ], md=4, className="mb-2"),
            dbc.Col([
                html.Label("Gün Seçiniz:", className="fw-bold mb-1", style={"color": ADU_LACIVERT, "fontSize": "0.88rem"}),
                dcc.Dropdown(id="filtre-gun", options=gun_secenekleri, value="ALL", clearable=False)
            ], md=4, className="mb-2"),
        ], className="p-3 rounded mb-3", style={"backgroundColor": BG_SAYFA, "border": f"1px solid {SINIR_RENGI}"}),
        
        html.Div(id="arsiv-kayit-bilgisi", className="mb-2 small fw-bold", style={"color": ADU_YESIL}),
        html.Div(id="arsiv-tablo-alani")
    ], className="p-4"), className="mt-3 adu-card"
)

tab2_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Günlük Kalori ve Besin Kümeleme Analizi", style={"color": ADU_LACIVERT, "fontWeight": "700"}),
        html.P("Öğünlerin günlük ortalama 2000 kcal enerji ihtiyacına oranı ve besin dengesi kümeleri.", style={"color": METIN_ALT, "fontSize": "0.92rem"}),
        dcc.Graph(figure=fig_kalori, config={'displayModeBar': False, 'scrollZoom': False}, className="mb-4"),
        html.Hr(style={"borderColor": SINIR_RENGI}),
        dcc.Graph(figure=fig_kume, config={'displayModeBar': False, 'scrollZoom': False})
    ], className="p-4"), className="mt-3 adu-card"
)

tab3_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Yemek Birliktelik Kuralı Madenciliği (Apriori)", style={"color": ADU_KIRMIZI, "fontWeight": "700"}),
        html.P("2025–2026 menü arşivinde en sık bir arada sunulan yemek eşleşmeleri ve istatistiksel ilişki güçleri.", style={"color": METIN_ALT, "fontSize": "0.92rem"}),
        dcc.Graph(figure=fig_birlik, config={'displayModeBar': False, 'scrollZoom': False}, className="mb-3"),
        html.Hr(style={"borderColor": SINIR_RENGI}),
        tablo_birlik
    ], className="p-4"), className="mt-3 adu-card"
)

# --- ALT BİLGİ BANDI (PROJE ÖZETİ & KURUMSAL FOOTER) ---
alt_bilgi_footer = html.Footer(
    dbc.Container([
        dbc.Row([
            dbc.Col([
                html.H6("Aydın Adnan Menderes Üniversitesi – Yemekhane Veri Analitiği ve Karar Destek Sistemi", className="fw-bold text-white mb-2"),
                html.P(
                    "Bu platform; üniversite yemekhane menülerinin besin dengesini incelemek, günlük kalori dağılımlarını izlemek ve "
                    "çok yıllı menü arşivinden veri madenciliği yöntemleriyle (K-Means Kümeleme & Apriori Birliktelik Analizi) "
                    "istatistiksel örüntüler çıkarmak amacıyla geliştirilmiştir.",
                    className="mb-0",
                    style={"color": "rgba(255,255,255,0.82)", "lineHeight": "1.6"}
                )
            ], md=8),
            dbc.Col([
                html.Div("Kullanılan Analitik Yöntemler", className="fw-bold text-white mb-2 text-md-end"),
                html.Div([
                    dbc.Badge("Otomatik Web Veri Toplama", style={"backgroundColor": ADU_YESIL}, className="me-1 mb-1"),
                    dbc.Badge("K-Means Besin Kümeleme", style={"backgroundColor": ADU_KIRMIZI}, className="me-1 mb-1"),
                    dbc.Badge("Apriori Birliktelik Kuralları", style={"backgroundColor": ADU_GRI}, className="mb-1")
                ], className="text-md-end")
            ], md=4, className="mt-3 mt-md-0 d-flex flex-column justify-content-center")
        ])
    ], fluid=True),
    className="adu-footer"
)

app.layout = html.Div([
    ust_baslik,
    dbc.Container([
        dbc.Tabs([
            dbc.Tab(tab1_icerik, label="Güncel Menü & Sıklık", tab_style={"cursor": "pointer"}),
            dbc.Tab(tab_arsiv_icerik, label="Tüm Menü Verileri (Ay/Hafta/Gün)", tab_style={"cursor": "pointer"}),
            dbc.Tab(tab2_icerik, label="Kalori & Kümeleme Analizi", tab_style={"cursor": "pointer"}),
            dbc.Tab(tab3_icerik, label="Birliktelik Kuralları", tab_style={"cursor": "pointer"})
        ])
    ], fluid=True, style={"maxWidth": "1380px"}),
    alt_bilgi_footer
])

# --- ARŞİV FİLTRELEME CALLBACK FONKSİYONU ---
@app.callback(
    [Output("arsiv-tablo-alani", "children"),
     Output("arsiv-kayit-bilgisi", "children")],
    [Input("filtre-ay", "value"),
     Input("filtre-hafta", "value"),
     Input("filtre-gun", "value")]
)
def arsiv_filtrele(secili_ay, secili_hafta, secili_gun):
    if df_arsiv.empty:
        return dbc.Alert("Arşiv verisi bulunamadı. Lütfen önce menu_kazimasi.py betiğini çalıştırın.", color="warning"), ""
        
    df_filtre = df_arsiv.copy()
    
    if secili_ay and secili_ay != "ALL":
        df_filtre = df_filtre[df_filtre["Ay_Etiket"] == secili_ay]
    if secili_hafta and secili_hafta != "ALL":
        df_filtre = df_filtre[df_filtre["Hafta_Etiket"] == secili_hafta]
    if secili_gun and secili_gun != "ALL":
        df_filtre = df_filtre[df_filtre["Gun_Etiket"] == secili_gun]
        
    if df_filtre.empty:
        return dbc.Alert("Seçilen filtrelere uygun menü kaydı bulunamadı.", color="info"), "Toplam 0 kayıt gösteriliyor."
        
    gosterim_sutunlari = ["Tarih", "Yemek_1", "Yemek_2", "Yemek_3", "Yemek_4"]
    mevcut_sutunlar = [s for s in gosterim_sutunlari if s in df_filtre.columns]
    
    df_sonuc = df_filtre[mevcut_sutunlar].rename(columns={
        "Tarih": "Tarih / Gün",
        "Yemek_1": "Çorba",
        "Yemek_2": "Ana Yemek",
        "Yemek_3": "Yardımcı Yemek",
        "Yemek_4": "Salata / Tatlı / İçecek"
    })
    
    tablo = dbc.Table.from_dataframe(df_sonuc, striped=True, bordered=True, hover=True, responsive=True, className="mt-2 mb-0")
    bilgi = f"Gösterilen Gün Sayısı: {len(df_sonuc)}"
    return tablo, bilgi

if __name__ == '__main__':
    app.run(debug=False, port=8050)