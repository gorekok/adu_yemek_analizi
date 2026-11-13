import dash
import dash_bootstrap_components as dbc
from dash import dcc, html
import pandas as pd
import plotly.express as px
import os

# Uygulamayı başlat ve modern FLATLY temasını ekle
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])
app.title = "ADÜ Menü Analiz Paneli"

# Veri setlerini yükleme
ham_menu_yolu = "data/raw/gunluk_menu.csv"
kume_yolu = "outputs/kumeleme_sonuclari.csv"
birliktelik_yolu = "outputs/birliktelik_sonuclari.csv"

# Verileri güvenli şekilde okuma
df_menu = pd.read_csv(ham_menu_yolu) if os.path.exists(ham_menu_yolu) else pd.DataFrame()
df_kume = pd.read_csv(kume_yolu) if os.path.exists(kume_yolu) else pd.DataFrame()
df_birlik = pd.read_csv(birliktelik_yolu) if os.path.exists(birliktelik_yolu) else pd.DataFrame()

# Tablo sütun isimlerini kullanıcı dostu hale getirme (Menü)
if not df_menu.empty:
    df_menu_display = df_menu.rename(columns={
        "Yemek_1": "Çorba",
        "Yemek_2": "Ana Yemek",
        "Yemek_3": "Yardımcı Yemek",
        "Yemek_4": "Salata / Garnitür"
    })
    tablo_menu = dbc.Table.from_dataframe(df_menu_display, striped=True, bordered=True, hover=True, responsive=True, className="mt-3")
else:
    tablo_menu = dbc.Alert("Menü verisi bulunamadı. Lütfen kazıma betiğini çalıştırın.", color="warning")

# Tablo sütun isimlerini kullanıcı dostu hale getirme (Birliktelik)
if not df_birlik.empty:
    # 1. Frozenset yazılarını ("frozenset({'Yemek'})") temizleme fonksiyonu
    def temizle_frozenset(deger):
        if isinstance(deger, str) and 'frozenset' in deger:
            return deger.replace("frozenset({'", "").replace("'})", "").replace("'", "")
        return deger

    # Sütunları temizle
    if 'antecedents' in df_birlik.columns and 'consequents' in df_birlik.columns:
        df_birlik['antecedents'] = df_birlik['antecedents'].apply(temizle_frozenset)
        df_birlik['consequents'] = df_birlik['consequents'].apply(temizle_frozenset)

    # 2. Gereksiz ve kafa karıştıran akademik sütunları sil (jaccard, certainty, kulczynski eklendi)
    sutunlar_sil = ['antecedent support', 'consequent support', 'representativity', 'leverage', 'conviction', 'zhangs_metric', 'jaccard', 'certainty', 'kulczynski']
    for sutun in sutunlar_sil:
        if sutun in df_birlik.columns:
            df_birlik = df_birlik.drop(columns=[sutun])
            
    # 3. Kalan sütunları tamamen "İnsan Diline" ve anlaşılır başlıklara çevir
    if 'antecedents' in df_birlik.columns:
        df_birlik_display = df_birlik.rename(columns={
            "antecedents": "Eğer Menüde Bu Varsa...",
            "consequents": "...Büyük İhtimalle Bu Da Çıkar",
            "support": "Genel Görülme Sıklığı",
            "confidence": "Birlikte Çıkma Olasılığı",
            "lift": "İlişki Gücü"
        })
        
        # 4. Sayıları uzatmak yerine Yüzde (%) formatına çevir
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
    tablo_birlik = dbc.Alert("Birliktelik analizi sonuçları bulunamadı. Lütfen analiz betiğini çalıştırın.", color="warning")
# Üst Menü (Navbar) Tasarımı
navbar = dbc.NavbarSimple(
    brand="🍽️ ADÜ Yemekhane Menü Analiz Paneli",
    brand_href="#",
    color="primary",
    dark=True,
    fluid=True,
    className="mb-4"
)

# Sekme 1: Güncel Menü
tab1_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Haftalık Güncel Menü", className="card-title text-primary"),
        html.Hr(),
        html.P("ADÜ Sağlık Kültür ve Spor Daire Başkanlığı sayfasından anlık çekilen güncel menü listesi.", className="text-muted"),
        tablo_menu
    ]),
    className="mt-3 shadow-sm"
)

# Kümeler için modern bilgi kartı (Legend)
kume_bilgi_karti = dbc.Card([
    dbc.CardBody([
        html.H5("🔍 Küme Renk Anahtarı", className="card-title mb-3"),
        html.Div([
            html.Div([
                html.Span("🟣 Mor – Küme 0:", style={"fontWeight": "bold", "color": "#6f42c1", "marginRight": "8px"}),
                html.Span("Daha düşük proteinli menüler. Genellikle 25–35 gram protein civarında.")
            ], className="mb-2"),
            html.Div([
                html.Span("🟢 Turkuaz – Küme 1:", style={"fontWeight": "bold", "color": "#20c997", "marginRight": "8px"}),
                html.Span("Orta protein seviyesine sahip, genellikle daha yüksek kalorili menüler.")
            ], className="mb-2"),
            html.Div([
                html.Span("🟡 Sarı – Küme 2:", style={"fontWeight": "bold", "color": "#ffc107", "marginRight": "8px"}),
                html.Span("Genellikle daha yüksek proteinli menüler.")
            ])
        ])
    ])
], className="mt-4 mb-4 border-start border-4 border-primary bg-light shadow-sm")

# Sekme 2: Kümeleme
tab2_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("K-Means Besin Dengesi Kümeleme", className="card-title text-success"),
        html.Hr(),
        html.P("Menülerin kalori ve protein değerlerine göre otomatik kümelenme analizi.", className="text-muted"),
        kume_bilgi_karti,
        dcc.Graph(
            figure=px.scatter(
                df_kume, 
                x="Toplam_Kalori", 
                y="Toplam_Protein", 
                color="Besin_Kumesi" if "Besin_Kumesi" in df_kume.columns else None,
                title="Besin Değerleri Dağılımı",
                template="plotly_white",
                color_continuous_scale=px.colors.sequential.Viridis
            ) if not df_kume.empty else px.scatter(title="Grafik çizilecek veri yok")
        )
    ]),
    className="mt-3 shadow-sm"
)

# Sekme 3: Birliktelik Kuralları
tab3_icerik = dbc.Card(
    dbc.CardBody([
        html.H4("Yemek Birliktelik Kuralı Madenciliği", className="card-title text-warning"),
        html.Hr(),
        html.P("Hangi yemeklerin genellikle bir arada çıktığını gösteren Apriori algoritması sonuçları (En güçlü 15 kural).", className="text-muted"),
        tablo_birlik
    ]),
    className="mt-3 shadow-sm"
)

# Ana Yerleşim (Layout)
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
                dbc.Tab(tab1_icerik, label="📅 Güncel Menü Verisi", tab_style={"cursor": "pointer"}),
                dbc.Tab(tab2_icerik, label="📈 Besin & Kümeleme Analizi", tab_style={"cursor": "pointer"}),
                dbc.Tab(tab3_icerik, label="🛒 Birliktelik Kuralları", tab_style={"cursor": "pointer"})
            ])
        ], md=9)
    ])
], fluid=True, style={"backgroundColor": "#f4f6f9", "minHeight": "100vh", "paddingBottom": "50px"})

if __name__ == '__main__':
    app.run(debug=True, port=8050)