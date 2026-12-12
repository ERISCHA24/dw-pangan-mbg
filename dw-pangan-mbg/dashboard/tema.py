"""Tema visual dashboard: palet hijau, font Times New Roman, template Plotly, dan komponen HTML.

Semua warna dan font dashboard diatur dari file ini (ditambah .streamlit/config.toml),
sehingga untuk mengganti tampilan cukup mengubah satu tempat.
"""
import html

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# ---------------------------------------------------------------------------
# 1. Font dan palet warna
# ---------------------------------------------------------------------------
FONT = "'Times New Roman', Times, 'Liberation Serif', serif"
FONT_PLOTLY = "Times New Roman, Times, Liberation Serif, serif"

# Sembilan tingkat hijau, dari paling gelap ke paling terang
HIJAU = {
    "hutan": "#0B3D2E",    # teks utama, judul
    "tua": "#1B4332",      # banner, sidebar
    "daun": "#2D6A4F",     # warna utama tombol & garis
    "utama": "#40916C",
    "segar": "#52B788",
    "muda": "#74C69D",
    "pucat": "#95D5B2",
    "embun": "#D8F3DC",    # latar kartu
    "latar": "#F4FAF5",    # latar halaman
}
# Hijau tambahan agar 10 komoditas tetap bisa dibedakan, tetapi masih satu keluarga warna
ZAITUN, LIMAU, TOSKA, PINUS = "#6A994E", "#A7C957", "#1E6F5C", "#386641"
GARIS_GRID = "#DDEEE1"

# Satu komoditas = satu warna yang sama di semua grafik
WARNA_KOMODITAS = {
    "Beras": HIJAU["tua"],
    "Daging Ayam": HIJAU["utama"],
    "Daging Sapi": ZAITUN,
    "Telur Ayam": LIMAU,
    "Bawang Merah": HIJAU["daun"],
    "Bawang Putih": HIJAU["pucat"],
    "Cabai Merah": TOSKA,
    "Cabai Rawit": HIJAU["segar"],
    "Gula Pasir": PINUS,
    "Minyak Goreng": HIJAU["muda"],
}
WARNA_FASE = {"Pra-MBG": HIJAU["pucat"], "MBG-2025": HIJAU["utama"], "MBG-2026": HIJAU["hutan"]}
WARNA_LEVEL = {"nasional": HIJAU["hutan"], "provinsi": HIJAU["utama"], "kab_kota": HIJAU["pucat"]}
SKALA_HIJAU = [HIJAU["latar"], HIJAU["embun"], HIJAU["pucat"], HIJAU["segar"], HIJAU["daun"], HIJAU["hutan"]]
URUTAN_WARNA = [HIJAU["tua"], HIJAU["segar"], ZAITUN, HIJAU["pucat"], TOSKA, LIMAU, HIJAU["daun"], PINUS,
                HIJAU["muda"], HIJAU["hutan"]]

# ---------------------------------------------------------------------------
# 2. Template Plotly: semua grafik otomatis memakai font & warna ini
# ---------------------------------------------------------------------------
pio.templates["hijau_tnr"] = go.layout.Template(
    layout=dict(
        font=dict(family=FONT_PLOTLY, size=14, color=HIJAU["hutan"]),
        title=dict(font=dict(family=FONT_PLOTLY, size=17, color=HIJAU["hutan"]), x=0, xanchor="left"),
        colorway=URUTAN_WARNA,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        separators=",.",                       # format Indonesia: 14.550 dan 3,5
        hoverlabel=dict(font=dict(family=FONT_PLOTLY, size=13), bgcolor="#FFFFFF",
                        bordercolor=HIJAU["daun"]),
        legend=dict(font=dict(family=FONT_PLOTLY, size=13), bgcolor="rgba(0,0,0,0)",
                    orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text=""),
        xaxis=dict(gridcolor=GARIS_GRID, linecolor=HIJAU["pucat"], zerolinecolor=GARIS_GRID,
                   title_font=dict(size=13), tickfont=dict(size=12)),
        yaxis=dict(gridcolor=GARIS_GRID, linecolor=HIJAU["pucat"], zerolinecolor=HIJAU["pucat"],
                   title_font=dict(size=13), tickfont=dict(size=12)),
        coloraxis=dict(colorscale=SKALA_HIJAU, colorbar=dict(tickfont=dict(family=FONT_PLOTLY))),
        margin=dict(l=10, r=10, t=50, b=10),
    )
)
pio.templates.default = "plotly_white+hijau_tnr"

KONFIG_PLOTLY = {"displaylogo": False,
                 "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"]}


def tampilkan(fig, tinggi=420):
    """Menampilkan grafik Plotly. theme=None supaya tema bawaan Streamlit tidak menimpa warna & font."""
    if fig.layout.title.text:          # beri ruang: judul di baris paling atas, legenda di bawahnya
        fig.update_layout(title=dict(y=0.985, yanchor="top", yref="container"),
                          margin=dict(t=max(fig.layout.margin.t or 0, 92)))
    fig.update_layout(height=tinggi)
    st.plotly_chart(fig, theme=None, config=KONFIG_PLOTLY)


def garis_mbg(fig, tanggal="2025-01-06"):
    """Menambahkan garis putus-putus 'MBG dimulai' pada grafik deret waktu."""
    fig.add_vline(x=tanggal, line_dash="dash", line_color=HIJAU["hutan"], line_width=1.2)
    fig.add_annotation(x=tanggal, y=0.99, yref="paper", text="MBG dimulai", showarrow=False, xshift=4,
                       xanchor="left", yanchor="top", font=dict(size=12, color=HIJAU["hutan"]),
                       bgcolor="rgba(255,255,255,0.85)")
    return fig


# ---------------------------------------------------------------------------
# 3. CSS: memastikan Times New Roman dipakai di semua teks, termasuk komponen HTML buatan sendiri
# ---------------------------------------------------------------------------
CSS = f"""
<style>
html, body, .stApp, .stMarkdown, .stMarkdown p, .stMarkdown li, .stCaption, label, button, input, textarea,
h1, h2, h3, h4, h5, h6, [data-testid="stMetricValue"], [data-testid="stMetricLabel"],
[data-baseweb="tab"] p, [data-testid="stPageLink"] p {{
    font-family: {FONT} !important;
}}
/* ikon bawaan Streamlit tetap memakai font ikon */
[data-testid="stIconMaterial"], .material-symbols-rounded, [class*="material-symbols"] {{
    font-family: "Material Symbols Rounded" !important;
}}
.block-container {{ padding-top: 3.2rem; max-width: 1280px; }}
h1, h2, h3 {{ color: {HIJAU["hutan"]}; letter-spacing: 0.2px; }}

/* banner judul halaman */
.banner {{
    background: linear-gradient(120deg, {HIJAU["hutan"]} 0%, {HIJAU["tua"]} 45%, {HIJAU["utama"]} 100%);
    border-radius: 14px; padding: 26px 30px 22px 30px; margin-bottom: 18px; color: #FFFFFF;
    box-shadow: 0 6px 18px rgba(11, 61, 46, 0.18);
}}
.banner .kecil {{ font-size: 0.85rem; letter-spacing: 2px; text-transform: uppercase; color: {HIJAU["pucat"]}; }}
.banner h1 {{ color: #FFFFFF !important; font-size: 2.05rem; margin: 4px 0 6px 0; padding: 0; line-height: 1.2; }}
.banner p {{ color: {HIJAU["embun"]}; font-size: 1.05rem; margin: 0; }}
.chip {{
    display: inline-block; margin: 12px 8px 0 0; padding: 3px 12px; border-radius: 999px;
    background: rgba(216, 243, 220, 0.16); border: 1px solid rgba(216, 243, 220, 0.45);
    color: #FFFFFF; font-size: 0.9rem;
}}

/* kartu KPI */
.kartu {{
    background: #FFFFFF; border: 1px solid {HIJAU["embun"]}; border-left: 6px solid {HIJAU["daun"]};
    border-radius: 12px; padding: 14px 16px 12px 16px; min-height: 168px;
    box-shadow: 0 2px 8px rgba(11, 61, 46, 0.06);
}}
.kartu .label {{ font-size: 0.92rem; color: {HIJAU["daun"]}; margin-bottom: 4px; }}
.kartu .nilai {{ font-size: 1.7rem; font-weight: 700; color: {HIJAU["hutan"]}; line-height: 1.15; }}
.kartu .catatan {{ font-size: 0.88rem; color: {HIJAU["utama"]}; margin-top: 4px; }}

/* judul bagian */
.judul-bagian {{ margin: 22px 0 4px 0; padding-bottom: 6px; border-bottom: 2px solid {HIJAU["embun"]}; }}
.judul-bagian .j {{ font-size: 1.35rem; font-weight: 700; color: {HIJAU["hutan"]}; }}
.judul-bagian .s {{ font-size: 0.98rem; color: {HIJAU["daun"]}; }}

/* kotak temuan / catatan */
.temuan {{
    background: {HIJAU["embun"]}; border-left: 5px solid {HIJAU["daun"]}; border-radius: 10px;
    padding: 12px 16px; margin: 6px 0 10px 0; color: {HIJAU["hutan"]}; font-size: 1.0rem;
}}
.temuan b {{ color: {HIJAU["tua"]}; }}
.catatan-kecil {{ color: {HIJAU["daun"]}; font-size: 0.9rem; }}

/* sidebar */
[data-testid="stSidebar"] .judul-sidebar {{ font-size: 1.35rem; font-weight: 700; color: #FFFFFF; margin-top: -8px; }}
[data-testid="stSidebar"] .sub-sidebar {{ font-size: 0.92rem; color: {HIJAU["pucat"]}; margin-bottom: 6px; }}
[data-testid="stSidebar"] .grup-sidebar {{ font-size: 0.8rem; letter-spacing: 1.5px; text-transform: uppercase;
    color: {HIJAU["pucat"]}; margin: 14px 0 2px 4px; }}

/* tab */
[data-baseweb="tab-list"] {{ gap: 6px; }}
[data-baseweb="tab"] {{ background: {HIJAU["embun"]}; border-radius: 8px 8px 0 0; padding: 6px 14px; }}
[aria-selected="true"][data-baseweb="tab"] {{ background: {HIJAU["daun"]}; }}
[aria-selected="true"][data-baseweb="tab"] p {{ color: #FFFFFF !important; }}
</style>
"""


def pasang_css():
    st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# 4. Komponen HTML
# ---------------------------------------------------------------------------
def _e(teks):
    return html.escape(str(teks))


def banner(kecil, judul, keterangan, chips=()):
    chip = "".join('<span class="chip">%s</span>' % _e(c) for c in chips)
    st.markdown('<div class="banner"><div class="kecil">%s</div><h1>%s</h1><p>%s</p>%s</div>'
                % (_e(kecil), _e(judul), _e(keterangan), chip), unsafe_allow_html=True)


def kartu(label, nilai, catatan=""):
    st.markdown('<div class="kartu"><div class="label">%s</div><div class="nilai">%s</div>'
                '<div class="catatan">%s</div></div>' % (_e(label), _e(nilai), _e(catatan)),
                unsafe_allow_html=True)


def baris_kartu(daftar):
    """daftar = [(label, nilai, catatan), ...] -> ditampilkan berjajar."""
    kolom = st.columns(len(daftar))
    for k, (label, nilai, catatan) in zip(kolom, daftar):
        with k:
            kartu(label, nilai, catatan)


def judul_bagian(judul, sub=""):
    st.markdown('<div class="judul-bagian"><div class="j">%s</div><div class="s">%s</div></div>'
                % (_e(judul), _e(sub)), unsafe_allow_html=True)


def temuan(teks_html):
    """Kotak berlatar hijau muda untuk temuan/insight. teks_html boleh berisi <b>."""
    st.markdown('<div class="temuan">%s</div>' % teks_html, unsafe_allow_html=True)


def catatan(teks):
    st.markdown('<div class="catatan-kecil">%s</div>' % _e(teks), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# 5. Format angka gaya Indonesia
# ---------------------------------------------------------------------------
def angka(x, desimal=0):
    if x is None or x != x:  # None atau NaN
        return "-"
    s = "{:,.{d}f}".format(float(x), d=desimal)
    return s.replace(",", "#").replace(".", ",").replace("#", ".")


def rupiah(x):
    return "-" if x is None or x != x else "Rp" + angka(x)


def persen(x, desimal=1, tanda=False):
    if x is None or x != x:
        return "-"
    awal = "+" if tanda and x > 0 else ""
    return awal + angka(x, desimal) + "%"


BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September",
         "Oktober", "November", "Desember"]


def tanggal_id(t, pendek=False):
    bulan = BULAN[t.month - 1][:3] if pendek else BULAN[t.month - 1]
    return "%d %s %d" % (t.day, bulan, t.year)


def periode_id(p):
    """'2026-10' -> 'Okt 2026'"""
    th, bl = str(p)[:4], int(str(p)[5:7])
    return "%s %s" % (BULAN[bl - 1][:3], th)
