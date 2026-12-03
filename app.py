import dash
import dash_bootstrap_components as dbc
from dash import dcc, html, Input, Output
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import re

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])
app.title = "ADÜ Menü Analiz Paneli"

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

# --- SEKME 1: GÜNCEL MENÜ ---
if not df_menu.empty:
    df_menu_display = df_menu.rename(columns={
        "Yemek_1": "Çorba", "Yemek_2": "Ana Yemek", "Yemek_3": "Yardımcı Yemek", "Yemek_4": "Salata / Garnitür"
    })
    tablo_menu = dbc.Table.from_dataframe(df_menu_display, striped=True, bordered=True, hover=True, responsive=True, className="mt-3")
else:
    tablo_menu = dbc.Alert("Güncel menü verisi bulunamadı. Lütfen kazıma betiğini çalıştırın.", color="warning")

# --- SEKME 3: BİRLİKTELİK KURALLARI ---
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
        
    tablo_birlik = dbc.Table.from_dataframe(df_birlik_display.head(15), striped=True, bordered=True, hover=True, responsive=True, className="mt-3 text-center")
else:
    tablo_birlik = dbc.Alert("Birliktelik analizi sonuçları bulunamadı.", color="warning")

# --- GERÇEK VERİLERDEN GÜNLÜK KALORİ GRAFİĞİ ---
def kalori_hesapla(row):
    toplam = 0
    for i in range(1, 5):
        metin = str(row.get(f"Yemek_{i}", ""))
        eslesme = re.search(r'(\d+)\s*cal', metin, re.IGNORECASE)
        if eslesme:
            toplam += int(eslesme.group(1))
    return toplam

if not df_arsiv.empty:
    df_kalori = df_arsiv.sort_values(by="DT", ascending=True).tail(15).copy()
    df_kalori["Toplam_Kalori"] = df_kalori.apply(kalori_hesapla, axis=1)
    df_kalori = df_kalori[df_kalori["Toplam_Kalori"] > 0]
    
    df_kalori["Tarih_TR"] = df_kalori["DT"].apply(lambda d: f"{d.day:02d} {aylar_tr[d.month]} {d.year}")
    
    def menu_ozeti_olustur(row):
        yemekler = []
        etiketler = [("Yemek_1", "Çorba"), ("Yemek_2", "Ana Yemek"), ("Yemek_3", "Yardımcı"), ("Yemek_4", "Ekstra")]
        for col, etiket in etiketler:
            if col in row and pd.notna(row[col]) and str(row[col]).strip():
                yemekler.append(f"<b>{etiket}:</b> {str(row[col]).strip()}")
        return "<br>".join(yemekler) if yemekler else "Menü detayı yok"

    df_kalori["Menu_Detay"] = df_kalori.apply(menu_ozeti_olustur, axis=1)

    fig_kalori = go.Figure(
        data=[
            go.Bar(
                x=df_kalori["Tarih_TR"],
                y=df_kalori["Toplam_Kalori"],
                text=df_kalori["Toplam_Kalori"].apply(lambda x: f"{x:.0f} kcal"),
                textposition="outside",
                marker=dict(
                    color=df_kalori["Toplam_Kalori"],
                    colorscale=[[0, "#2ecc71"], [0.5, "#f1c40f"], [1, "#e74c3c"]],
                    showscale=True,
                    colorbar=dict(title="Kalori (kcal)", thickness=15)
                ),
                customdata=df_kalori["Menu_Detay"],
                hovertemplate="<b>📅 %{x}</b><br>🔥 <b>Toplam Kalori:</b> %{y:.0f} kcal<br>─────────────────<br>%{customdata}<extra></extra>"
            )
        ]
    )
    fig_kalori.update_layout(
        title="<b>Günlük Menü Kalori Dağılımı (Gerçek Menü Verileri)</b>",
        xaxis=dict(title="", type="category", tickangle=-30, fixedrange=True),
        yaxis=dict(title="Kalori (kcal)", range=[0, df_kalori["Toplam_Kalori"].max() * 1.18], gridcolor="#ecf0f1", fixedrange=True),
        plot_bgcolor="white", paper_bgcolor="white", margin=dict(t=60, b=60, l=50, r=20), height=430
    )
else:
    fig_kalori = px.bar(title="Günlük kalori grafiği için gerçek menü verisi bulunamadı.")

# --- ÜST MENÜ VE SEKMELER ---
navbar = dbc.NavbarSimple(
    brand="🍽️ ADÜ Yemekhane Menü Analiz Paneli",
    brand_href="#", color="primary", dark=True, fluid=True, className="mb-4"
)

tab1_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Aktif Dönem Güncel Menü Listesi", className="card-title text-primary"),
        html.Hr(),
        html.P("ADÜ Sağlık Kültür ve Spor Daire Başkanlığı sayfasından anlık çekilen bu hafta ve gelecek haftanın menü listesi.", className="text-muted"),
        tablo_menu
    ]), className="mt-3 shadow-sm"
)

tab_arsiv_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Tüm Menü Verileri (Ay / Hafta / Gün Filtreli Arşiv)", className="card-title text-info"),
        html.Hr(),
        html.P("ADÜ yemekhane sayfasından kazınarak kalıcı arşivde biriktirilen tüm menüleri ay, hafta veya gün bazında filtreleyerek inceleyebilirsiniz.", className="text-muted"),
        
        dbc.Row([
            dbc.Col([
                html.Label("📅 Ay Seçiniz:", className="fw-bold mb-1"),
                dcc.Dropdown(id="filtre-ay", options=ay_secenekleri, value="ALL", clearable=False)
            ], md=4, className="mb-2"),
            dbc.Col([
                html.Label("🗓️ Hafta Seçiniz:", className="fw-bold mb-1"),
                dcc.Dropdown(id="filtre-hafta", options=hafta_secenekleri, value="ALL", clearable=False)
            ], md=4, className="mb-2"),
            dbc.Col([
                html.Label("📌 Gün Seçiniz:", className="fw-bold mb-1"),
                dcc.Dropdown(id="filtre-gun", options=gun_secenekleri, value="ALL", clearable=False)
            ], md=4, className="mb-2"),
        ], className="p-3 bg-light rounded border mb-3"),
        
        html.Div(id="arsiv-kayit-bilgisi", className="mb-2 text-muted small fw-bold"),
        html.Div(id="arsiv-tablo-alani")
    ]), className="mt-3 shadow-sm"
)

kume_bilgi_karti = dbc.Card([
    dbc.CardBody([
        html.H5("🔍 Küme Renk Anahtarı", className="card-title mb-3"),
        html.Div([
            html.Div([html.Span("🟣 Mor – Küme 0:", style={"fontWeight": "bold", "color": "#6f42c1", "marginRight": "8px"}), html.Span("Daha düşük proteinli menüler. Genellikle 25–35 gram protein civarında.")], className="mb-2"),
            html.Div([html.Span("🟢 Turkuaz – Küme 1:", style={"fontWeight": "bold", "color": "#20c997", "marginRight": "8px"}), html.Span("Orta protein seviyesine sahip, genellikle daha yüksek kalorili menüler.")], className="mb-2"),
            html.Div([html.Span("🟡 Sarı – Küme 2:", style={"fontWeight": "bold", "color": "#ffc107", "marginRight": "8px"}), html.Span("Genellikle daha yüksek proteinli menüler.")])
        ])
    ])
], className="mt-4 mb-4 border-start border-4 border-primary bg-light shadow-sm")

tab2_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Günlük Kalori ve Besin Dengesi Analizi", className="card-title text-success"),
        html.Hr(),
        dcc.Graph(figure=fig_kalori, config={'displayModeBar': False, 'scrollZoom': False}, className="mb-4"),
        html.Hr(),
        kume_bilgi_karti,
        dcc.Graph(
            figure=px.scatter(
                df_kume, x="Toplam_Kalori", y="Toplam_Protein",
                color="Besin_Kumesi" if "Besin_Kumesi" in df_kume.columns else None,
                title="Besin Değerleri (Kalori - Protein) Kümeleme Dağılımı",
                template="plotly_white", color_continuous_scale=px.colors.sequential.Viridis
            ) if not df_kume.empty else px.scatter(title="Grafik çizilecek veri yok"),
            config={'displayModeBar': False}
        )
    ]), className="mt-3 shadow-sm"
)

tab3_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Yemek Birliktelik Kuralı Madenciliği", className="card-title text-warning"),
        html.Hr(),
        html.P("Hangi yemeklerin genellikle bir arada çıktığını gösteren Apriori algoritması sonuçları (Tekilleştirilmiş en güçlü 15 kural).", className="text-muted"),
        tablo_birlik
    ]), className="mt-3 shadow-sm"
)

app.layout = dbc.Container([
    navbar,
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Proje Özeti", className="card-title"),
                    html.P("Bu panel, veri madenciliği ve istatistiksel analiz yöntemleri kullanılarak ADÜ kampüs menülerinin incelenmesi amacıyla geliştirilmiştir.", className="card-text"),
                    dbc.Badge("Veri Analitiği", color="info", className="me-1"),
                    dbc.Badge("Makine Öğrenmesi", color="success", className="me-1"),
                    dbc.Badge("Web Kazıma", color="warning")
                ])
            ], className="mb-4 shadow-sm")
        ], md=3),
        
        dbc.Col([
            dbc.Tabs([
                dbc.Tab(tab1_icerik, label="📅 Güncel Menü", tab_style={"cursor": "pointer"}),
                dbc.Tab(tab_arsiv_icerik, label="🗂️ Tüm Menü Verileri (Ay/Hafta/Gün)", tab_style={"cursor": "pointer"}),
                dbc.Tab(tab2_icerik, label="📈 Kalori & Kümeleme Analizi", tab_style={"cursor": "pointer"}),
                dbc.Tab(tab3_icerik, label="🛒 Birliktelik Kuralları", tab_style={"cursor": "pointer"})
            ])
        ], md=9)
    ])
], fluid=True, style={"backgroundColor": "#f4f6f9", "minHeight": "100vh", "paddingBottom": "50px"})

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
    
    tablo = dbc.Table.from_dataframe(df_sonuc, striped=True, bordered=True, hover=True, responsive=True, className="mt-2")
    bilgi = f"Gösterilen Gün Sayısı: {len(df_sonuc)}"
    return tablo, bilgi

if __name__ == '__main__':
    app.run(debug=True, port=8050)