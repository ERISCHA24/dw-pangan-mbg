"""Halaman Tren Harga (BQ-03 dan BQ-06): harga & perubahan tahunan per wilayah, serta perbandingan
kab/kota dengan provinsi dan nasional."""
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import data
import tema

LABEL_LEVEL = {"nasional": "Nasional", "provinsi": "Provinsi", "kab_kota": "Kabupaten/Kota"}
PRIORITAS = ["Beras", "Telur Ayam", "Daging Ayam", "Cabai Rawit"]


def _filter(d):
    hl = d["v_harga_lengkap"]
    komoditas = data.daftar_komoditas(d)
    per = data.daftar_periode(d)
    k1, k2, k3 = st.columns([1.4, 0.8, 1.2])
    with k1:
        pilih = st.multiselect("Komoditas", komoditas, default=[k for k in PRIORITAS if k in komoditas],
                               key="tren_kom")
    with k2:
        level = st.selectbox("Tingkat wilayah", list(LABEL_LEVEL), format_func=LABEL_LEVEL.get, key="tren_level")
    with k3:
        opsi = sorted(hl.loc[hl["level_wilayah"] == level, "nama_wilayah"].unique())
        wil = st.selectbox("Wilayah", opsi, key="tren_wil")
    rentang = st.select_slider("Rentang periode", options=per, value=(per[0], per[-1]),
                               format_func=tema.periode_id, key="tren_rentang")
    return pilih, level, wil, rentang


def tampil(d):
    tema.banner("Analisis", "Tren Harga Pangan",
                "Bagaimana harga setiap komoditas bergerak dari bulan ke bulan, sebelum dan sesudah program MBG?",
                chips=["BQ-03 perubahan tahunan", "BQ-06 kab/kota vs provinsi vs nasional"])
    pilih, level, wil, (p0, p1) = _filter(d)
    if not pilih:
        st.info("Pilih minimal satu komoditas.")
        return

    hl = d["v_harga_lengkap"]
    sub = hl[(hl["nama_wilayah"] == wil) & (hl["nama_komoditas"].isin(pilih))
             & (hl["periode_bulan"] >= p0) & (hl["periode_bulan"] <= p1)].sort_values("tanggal")

    tab1, tab2, tab3 = st.tabs(["Harga (Rp)", "Indeks harga", "Perubahan tahunan"])
    with tab1:
        log = st.toggle("Skala logaritma (berguna bila daging sapi membuat garis lain terlihat datar)",
                        key="tren_log")
        fig = px.line(sub, x="tanggal", y="harga_rp", color="nama_komoditas", markers=True,
                      color_discrete_map=tema.WARNA_KOMODITAS, log_y=log,
                      labels={"tanggal": "", "harga_rp": "Harga (Rp per satuan)", "nama_komoditas": "Komoditas"})
        fig.update_traces(hovertemplate="%{x|%d %b %Y}<br>Rp%{y:,.0f}<extra>%{fullData.name}</extra>")
        fig.update_layout(title="Harga di %s" % wil)
        tema.tampilkan(tema.garis_mbg(fig), 460)
    with tab2:
        ind = data.indeks_harga(sub)
        fig = px.line(ind, x="tanggal", y="indeks", color="nama_komoditas", markers=True,
                      color_discrete_map=tema.WARNA_KOMODITAS,
                      labels={"tanggal": "", "indeks": "Indeks (awal rentang = 100)", "nama_komoditas": "Komoditas"})
        fig.add_hline(y=100, line_color=tema.HIJAU["pucat"], line_width=1)
        fig.update_layout(title="Indeks harga di %s (awal rentang = 100)" % wil)
        tema.tampilkan(tema.garis_mbg(fig), 460)
    with tab3:
        y = d["v_harga_yoy"]
        y = y[(y["nama_wilayah"] == wil) & (y["nama_komoditas"].isin(pilih))
              & (y["periode_bulan"] >= p0) & (y["periode_bulan"] <= p1)].sort_values("periode_bulan")
        if y.empty:
            st.info("Perubahan tahunan baru tersedia mulai bulan ke-13 data (butuh pembanding tahun lalu).")
        else:
            fig = px.bar(y, x="periode_bulan", y="perubahan_yoy_pct", color="nama_komoditas", barmode="group",
                         color_discrete_map=tema.WARNA_KOMODITAS,
                         labels={"periode_bulan": "", "perubahan_yoy_pct": "Perubahan vs tahun lalu (%)",
                                 "nama_komoditas": "Komoditas"})
            fig.update_traces(hovertemplate="%{x}<br>%{y:.2f}%<extra>%{fullData.name}</extra>")
            fig.add_hline(y=0, line_color=tema.HIJAU["hutan"], line_width=1)
            fig.update_layout(title="Perubahan harga tahunan di %s" % wil)
            tema.tampilkan(fig, 460)

    # ------------------------------------------------------------------ BQ-06
    tema.judul_bagian("Bandingkan kab/kota dengan provinsi dan nasional (BQ-06)",
                      "Apakah harga di daerah Anda lebih mahal dari rata-rata provinsi dan nasional?")
    kab = hl[hl["level_wilayah"] == "kab_kota"]
    daftar_kab = sorted(kab["nama_wilayah"].unique())
    c1, c2 = st.columns(2)
    with c1:
        bawaan = daftar_kab.index("Kota Banjarmasin") if "Kota Banjarmasin" in daftar_kab else 0
        kota = st.selectbox("Kabupaten/kota", daftar_kab, index=bawaan, key="tren_kota")
    with c2:
        kom = st.selectbox("Komoditas", data.daftar_komoditas(d), key="tren_kom_banding")
    prov = kab.loc[kab["nama_wilayah"] == kota, "nama_provinsi"].iloc[0]
    tiga = hl[(hl["nama_komoditas"] == kom) & (
        (hl["nama_wilayah"] == kota) | ((hl["level_wilayah"] == "provinsi") & (hl["nama_wilayah"] == prov))
        | (hl["level_wilayah"] == "nasional"))].sort_values("tanggal")
    fig = go.Figure()
    for nama, warna, lebar in ((kota, tema.HIJAU["hutan"], 3), (prov, tema.HIJAU["segar"], 2),
                               ("Nasional (Semua Provinsi)", tema.HIJAU["pucat"], 2)):
        g = tiga[tiga["nama_wilayah"] == nama]
        fig.add_trace(go.Scatter(x=g["tanggal"], y=g["harga_rp"], name=nama, mode="lines+markers",
                                 line=dict(color=warna, width=lebar), marker=dict(size=5),
                                 hovertemplate="%{x|%d %b %Y}<br>Rp%{y:,.0f}<extra>" + nama + "</extra>"))
    fig.update_layout(title="%s: %s vs %s vs nasional" % (kom, kota, prov), yaxis_title="Harga (Rp)")
    tema.tampilkan(tema.garis_mbg(fig), 420)

    terakhir = tiga[tiga["tanggal"] == tiga["tanggal"].max()].set_index("nama_wilayah")["harga_rp"]
    if kota in terakhir and "Nasional (Semua Provinsi)" in terakhir:
        selisih = 100 * (terakhir[kota] / terakhir["Nasional (Semua Provinsi)"] - 1)
        arah = "lebih mahal" if selisih > 0 else "lebih murah"
        tema.temuan("Pada periode terbaru, harga %s di <b>%s</b> %s <b>%s</b> dibanding rata-rata nasional "
                    "(%s vs %s)." % (kom.lower(), kota, arah, tema.persen(abs(selisih)),
                                     tema.rupiah(terakhir[kota]), tema.rupiah(terakhir["Nasional (Semua Provinsi)"])))
