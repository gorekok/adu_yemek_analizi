import dash
import dash_bootstrap_components as dbc
from dash import dcc, html, Input, Output
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
import os
import re

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])
app.title = "Adnan Menderes Üniversitesi Yemekhane Analiz Paneli"

# Renk Paleti (Antrasit / Koyu Gri + Altın Sarısı + Zümrüt Yeşili)
BG_ANA = "#121417"
BG_KART = "#1e2126"
BG_UST = "#181a1f"
RENK_SARI = "#eab308"
RENK_YESIL = "#10b981"
RENK_METIN = "#f3f4f6"
RENK_ALT_METIN = "#9ca3af"
RENK_IZGARA = "#2d323b"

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
        "Yemek_1": "Çorba", "Yemek_2": "Ana Yemek", "Yemek_3": "Yardımcı Yemek", "Yemek_4": "Salata / Garnitür"
    })
    tablo_menu = dbc.Table.from_dataframe(df_menu_display, striped=True, bordered=True, hover=True, responsive=True, color="dark", className="mt-3")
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
        textfont=dict(color=RENK_METIN, size=11),
        marker=dict(
            color=RENK_YESIL,
            line=dict(color="#059669", width=1.2)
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
    
    # Çakışmayı önlemek için çizgiyi ve etiketini üst sağa temizce yerleştirme
    fig_kalori.add_shape(
        type="line",
        x0=-0.5, x1=len(df_kalori) - 0.5,
        y0=ort_kalori, y1=ort_kalori,
        line=dict(color=RENK_SARI, width=2, dash="dot")
    )
    fig_kalori.add_annotation(
        x=len(df_kalori) - 0.5,
        y=df_kalori["Toplam_Kalori"].max() * 1.28,
        text=f"<b>--- Dönem Ortalaması: {ort_kalori:.0f} kcal (Günlük 2000 kcal ihtiyacın %{ort_yuzde:.0f}'i)</b>",
        showarrow=False,
        xanchor="right",
        font=dict(color=RENK_SARI, size=12)
    )

    fig_kalori.update_layout(
        title=dict(text="<b>Günlük Menü Kalorisi ve Günlük İhtiyaca (2000 kcal) Oranı</b>", font=dict(color=RENK_METIN, size=16)),
        xaxis=dict(title="", type="category", tickangle=-25, fixedrange=True, tickfont=dict(color=RENK_METIN), showgrid=False),
        yaxis=dict(
            title=dict(text="Kalori (kcal)", font=dict(color=RENK_ALT_METIN)),
            range=[0, df_kalori["Toplam_Kalori"].max() * 1.35],
            gridcolor=RENK_IZGARA,
            tickfont=dict(color=RENK_ALT_METIN),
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
        color_discrete_sequence=[RENK_SARI, RENK_YESIL, "#38bdf8"]
    )
    fig_kume.update_traces(marker=dict(size=14, line=dict(width=1.5, color=BG_ANA), opacity=0.95))
    fig_kume.update_layout(
        title=dict(font=dict(color=RENK_METIN, size=16)),
        plot_bgcolor=BG_KART,
        paper_bgcolor=BG_KART,
        font=dict(color=RENK_METIN),
        xaxis=dict(gridcolor=RENK_IZGARA, fixedrange=True, tickfont=dict(color=RENK_ALT_METIN)),
        yaxis=dict(gridcolor=RENK_IZGARA, fixedrange=True, tickfont=dict(color=RENK_ALT_METIN)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font=dict(color=RENK_METIN)),
        margin=dict(t=75, b=50, l=55, r=25),
        height=410
    )
else:
    fig_kume = px.scatter(title="Kümeleme grafiği için veri bulunamadı.")

# --- GRAFİK 3: EN SIK ÇIKAN YEMEKLER (SİTE RENKLERİYLE UYUMLU) ---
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
            textfont=dict(color=RENK_METIN),
            marker=dict(color=RENK_SARI, line=dict(color="#ca8a04", width=1))
        ))
        fig_siklik.update_layout(
            title=dict(text="<b>Menülerde En Sık Tekrar Eden İlk 10 Yemek</b>", font=dict(color=RENK_METIN, size=16)),
            plot_bgcolor=BG_KART,
            paper_bgcolor=BG_KART,
            xaxis=dict(title=dict(text="Çıkma Sayısı (Gün)", font=dict(color=RENK_ALT_METIN)), range=[0, df_sik["Sayı"].max() + 1.5], gridcolor=RENK_IZGARA, tickfont=dict(color=RENK_ALT_METIN), fixedrange=True),
            yaxis=dict(title="", tickfont=dict(color=RENK_METIN), fixedrange=True),
            margin=dict(t=55, b=40, l=190, r=40),
            height=380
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
            text=df_birlik_top["Güven (%)"].apply(lambda x: f"%{x:.0f}"),
            textposition="outside",
            textfont=dict(color=RENK_METIN),
            marker=dict(color=RENK_YESIL, line=dict(color="#059669", width=1))
        ))
        fig_birlik.update_layout(
            title=dict(text="<b>En Güçlü Birliktelik Kuralları (Birlikte Çıkma Olasılığı %)</b>", font=dict(color=RENK_METIN, size=16)),
            plot_bgcolor=BG_KART,
            paper_bgcolor=BG_KART,
            xaxis=dict(title=dict(text="Birlikte Çıkma Olasılığı (%)", font=dict(color=RENK_ALT_METIN)), range=[0, 118], gridcolor=RENK_IZGARA, tickfont=dict(color=RENK_ALT_METIN), fixedrange=True),
            yaxis=dict(title="", tickfont=dict(color=RENK_METIN), fixedrange=True),
            margin=dict(t=55, b=40, l=250, r=40),
            height=390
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
        
    tablo_birlik = dbc.Table.from_dataframe(df_birlik_display.head(15), striped=True, bordered=True, hover=True, responsive=True, color="dark", className="mt-3 text-center")
else:
    fig_birlik = px.bar(title="Birliktelik verisi yok.")
    tablo_birlik = dbc.Alert("Birliktelik analizi sonuçları bulunamadı.", color="warning")

# --- ÜST BAŞLIK (EMOJİSİZ) ---
navbar = dbc.NavbarSimple(
    brand="Adnan Menderes Üniversitesi Yemekhane Analiz Paneli",
    brand_href="#",
    color=BG_UST,
    dark=True,
    fluid=True,
    className="mb-4 border-bottom border-secondary",
    brand_style={"fontWeight": "bold", "color": RENK_SARI, "fontSize": "1.25rem"}
)

kart_stili = {"backgroundColor": BG_KART, "border": f"1px solid {RENK_IZGARA}", "color": RENK_METIN}

# --- SEKMELER ---
tab1_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Aktif Dönem Güncel Menü Listesi", style={"color": RENK_SARI}),
        html.Hr(style={"borderColor": RENK_IZGARA}),
        html.P("ADÜ Sağlık Kültür ve Spor Daire Başkanlığı sayfasından çekilen en güncel menüler (en yeni tarih en üstte).", style={"color": RENK_ALT_METIN}),
        tablo_menu,
        html.Hr(className="my-4", style={"borderColor": RENK_IZGARA}),
        dcc.Graph(figure=fig_siklik, config={'displayModeBar': False})
    ]), className="mt-3 shadow", style=kart_stili
)

tab_arsiv_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Tüm Menü Verileri (Ay / Hafta / Gün Filtreli Arşiv)", style={"color": RENK_SARI}),
        html.Hr(style={"borderColor": RENK_IZGARA}),
        html.P("Web kazıma ile biriktirilen ve SKS arşivinden aktarılan tüm menüleri ay, hafta veya gün bazında filtreleyerek inceleyebilirsiniz.", style={"color": RENK_ALT_METIN}),
        
        dbc.Row([
            dbc.Col([
                html.Label("Ay Seçiniz:", className="fw-bold mb-1", style={"color": RENK_METIN}),
                dcc.Dropdown(id="filtre-ay", options=ay_secenekleri, value="ALL", clearable=False, style={"color": "#111827"})
            ], md=4, className="mb-2"),
            dbc.Col([
                html.Label("Hafta Seçiniz:", className="fw-bold mb-1", style={"color": RENK_METIN}),
                dcc.Dropdown(id="filtre-hafta", options=hafta_secenekleri, value="ALL", clearable=False, style={"color": "#111827"})
            ], md=4, className="mb-2"),
            dbc.Col([
                html.Label("Gün Seçiniz:", className="fw-bold mb-1", style={"color": RENK_METIN}),
                dcc.Dropdown(id="filtre-gun", options=gun_secenekleri, value="ALL", clearable=False, style={"color": "#111827"})
            ], md=4, className="mb-2"),
        ], className="p-3 rounded mb-3", style={"backgroundColor": BG_UST, "border": f"1px solid {RENK_IZGARA}"}),
        
        html.Div(id="arsiv-kayit-bilgisi", className="mb-2 small fw-bold", style={"color": RENK_YESIL}),
        html.Div(id="arsiv-tablo-alani")
    ]), className="mt-3 shadow", style=kart_stili
)

tab2_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Günlük Kalori ve Besin Kümeleme Analizi", style={"color": RENK_YESIL}),
        html.Hr(style={"borderColor": RENK_IZGARA}),
        dcc.Graph(figure=fig_kalori, config={'displayModeBar': False, 'scrollZoom': False}, className="mb-4"),
        html.Hr(style={"borderColor": RENK_IZGARA}),
        dcc.Graph(figure=fig_kume, config={'displayModeBar': False, 'scrollZoom': False})
    ]), className="mt-3 shadow", style=kart_stili
)

tab3_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Yemek Birliktelik Kuralı Madenciliği (Apriori)", style={"color": RENK_SARI}),
        html.Hr(style={"borderColor": RENK_IZGARA}),
        dcc.Graph(figure=fig_birlik, config={'displayModeBar': False, 'scrollZoom': False}, className="mb-3"),
        html.Hr(style={"borderColor": RENK_IZGARA}),
        html.P("Hangi yemeklerin genellikle bir arada çıktığını gösteren en güçlü 15 birliktelik kuralı:", style={"color": RENK_ALT_METIN}),
        tablo_birlik
    ]), className="mt-3 shadow", style=kart_stili
)

app.layout = dbc.Container([
    navbar,
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Proje Özeti", style={"color": RENK_SARI}),
                    html.Hr(style={"borderColor": RENK_IZGARA}),
                    html.P(
                        "Bu panel, veri madenciliği ve istatistiksel analiz yöntemleri kullanılarak ADÜ kampüs menülerinin incelenmesi amacıyla geliştirilmiştir.",
                        className="small", style={"color": RENK_ALT_METIN}
                    ),
                    dbc.Badge("Veri Analitiği", style={"backgroundColor": RENK_YESIL, "color": "#fff"}, className="me-1 mb-1"),
                    dbc.Badge("K-Means Kümeleme", style={"backgroundColor": RENK_SARI, "color": "#111827"}, className="me-1 mb-1"),
                    dbc.Badge("Apriori Kuralları", color="secondary", className="mb-1")
                ])
            ], className="mb-4 shadow", style=kart_stili)
        ], md=3),
        
        dbc.Col([
            dbc.Tabs([
                dbc.Tab(tab1_icerik, label="Güncel Menü & Sıklık", tab_style={"cursor": "pointer"}, label_style={"color": RENK_METIN}, active_label_style={"color": RENK_SARI, "fontWeight": "bold"}),
                dbc.Tab(tab_arsiv_icerik, label="Tüm Menü Verileri (Ay/Hafta/Gün)", tab_style={"cursor": "pointer"}, label_style={"color": RENK_METIN}, active_label_style={"color": RENK_SARI, "fontWeight": "bold"}),
                dbc.Tab(tab2_icerik, label="Kalori & Kümeleme Analizi", tab_style={"cursor": "pointer"}, label_style={"color": RENK_METIN}, active_label_style={"color": RENK_YESIL, "fontWeight": "bold"}),
                dbc.Tab(tab3_icerik, label="Birliktelik Kuralları", tab_style={"cursor": "pointer"}, label_style={"color": RENK_METIN}, active_label_style={"color": RENK_SARI, "fontWeight": "bold"})
            ])
        ], md=9)
    ])
], fluid=True, style={"backgroundColor": BG_ANA, "minHeight": "100vh", "paddingBottom": "50px"})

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
        "Yemek_4": "Salata / Tatlı / Meyve"
    })
    
    tablo = dbc.Table.from_dataframe(df_sonuc, striped=True, bordered=True, hover=True, responsive=True, color="dark", className="mt-2")
    bilgi = f"Gösterilen Gün Sayısı: {len(df_sonuc)}"
    return tablo, bilgi

if __name__ == '__main__':
    app.run(debug=False, port=8050)