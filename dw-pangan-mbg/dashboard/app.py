"""Dashboard Streamlit DW-PANGAN-MBG.

Jalankan dari folder proyek (folder yang berisi .streamlit/config.toml):
    streamlit run dashboard/app.py
"""
import streamlit as st

st.set_page_config(
    page_title="DW Pangan MBG",
    page_icon=":material/eco:",
    layout="wide",
    initial_sidebar_state="expanded",
)

import data                                    # noqa: E402  (setelah set_page_config)
import tema                                    # noqa: E402
from halaman import acuan, kualitas, mbg, ringkasan, tentang, tren, unduh, wilayah   # noqa: E402

tema.pasang_css()

# ---------------------------------------------------------------------------
# Data (sekali muat, disimpan di cache)
# ---------------------------------------------------------------------------
try:
    D, INFO = data.muat_semua()
except Exception as e:                         # tidak ada database dan tidak ada snapshot
    st.error("Data belum tersedia: %s" % e)
    st.stop()

# ---------------------------------------------------------------------------
# Navigasi halaman
# ---------------------------------------------------------------------------
def hal_ringkasan():
    ringkasan.tampil(D, INFO)


def hal_tren():
    tren.tampil(D)


def hal_acuan():
    acuan.tampil(D)


def hal_wilayah():
    wilayah.tampil(D)


def hal_mbg():
    mbg.tampil(D)


def hal_kualitas():
    kualitas.tampil(D)


def hal_unduh():
    unduh.tampil(D)


def hal_tentang():
    tentang.tampil(D, INFO)


GRUP = {
    "Analisis": [
        st.Page(hal_ringkasan, title="Ringkasan", icon=":material/dashboard:", default=True),
        st.Page(hal_tren, url_path="tren-harga", title="Tren Harga", icon=":material/show_chart:"),
        st.Page(hal_acuan, url_path="kepatuhan-acuan", title="Kepatuhan HAP/HET", icon=":material/rule:"),
        st.Page(hal_wilayah, url_path="disparitas-wilayah", title="Disparitas Wilayah", icon=":material/map:"),
        st.Page(hal_mbg, url_path="harga-dan-mbg", title="Harga & Program MBG", icon=":material/restaurant:"),
    ],
    "Data": [
        st.Page(hal_kualitas, url_path="kualitas-data", title="Kualitas Data", icon=":material/fact_check:"),
        st.Page(hal_unduh, url_path="unduh-data", title="Unduh Data", icon=":material/download:"),
        st.Page(hal_tentang, url_path="tentang", title="Tentang", icon=":material/info:"),
    ],
}
# Menu bawaan disembunyikan supaya judul dashboard bisa diletakkan di atas menu
halaman = st.navigation(GRUP, position="hidden")

with st.sidebar:
    st.markdown('<div class="judul-sidebar">DW-PANGAN-MBG</div>'
                '<div class="sub-sidebar">Harga pangan strategis &amp; program Makan Bergizi Gratis</div>',
                unsafe_allow_html=True)
    for nama_grup, daftar in GRUP.items():
        st.markdown('<div class="grup-sidebar">%s</div>' % nama_grup, unsafe_allow_html=True)
        for pg in daftar:
            st.page_link(pg, label=pg.title, icon=pg.icon)
    st.divider()
    st.caption("Sumber data: **%s**" % INFO["sumber"])
    st.caption("Diperbarui: %s" % INFO["waktu"])
    if INFO.get("pesan"):
        st.caption(INFO["pesan"])
    if st.button("Muat ulang data", icon=":material/refresh:"):
        st.cache_data.clear()
        st.rerun()

halaman.run()
