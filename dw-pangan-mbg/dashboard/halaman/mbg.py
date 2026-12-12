"""Halaman Harga & Program MBG (BQ-02 dan BQ-04): harga per fase MBG dan kaitannya dengan jumlah SPPG."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import data
import tema

URUT_FASE = ["Pra-MBG", "MBG-2025", "MBG-2026"]


def _fase(d):
    tema.judul_bagian("Harga per fase MBG (BQ-04)",
                      "Pra-MBG = sebelum 6 Januari 2025. Perubahan dihitung dari rata-rata harga fase Pra-MBG.")
    rf = d["v_ringkasan_fase"]
    nas = rf[rf["level_wilayah"] == "nasional"].copy()
    awal = nas[nas["fase_mbg"] == "Pra-MBG"].set_index("nama_komoditas")["harga_rata2"]
    nas["vs_pra"] = 100 * (nas["harga_rata2"] / nas["nama_komoditas"].map(awal) - 1)

    kiri, kanan = st.columns(2)
    with kiri:
        g = nas[nas["fase_mbg"] != "Pra-MBG"]
        fig = px.bar(g, x="nama_komoditas", y="vs_pra", color="fase_mbg", barmode="group",
                     color_discrete_map=tema.WARNA_FASE, category_orders={"fase_mbg": URUT_FASE},
                     labels={"nama_komoditas": "", "vs_pra": "Perubahan vs Pra-MBG (%)", "fase_mbg": "Fase"})
        fig.update_traces(hovertemplate="<b>%{x}</b><br>%{y:.1f}%<extra>%{fullData.name}</extra>")
        fig.add_hline(y=0, line_color=tema.HIJAU["hutan"], line_width=1)
        fig.update_layout(title="Rata-rata harga nasional dibanding fase Pra-MBG", xaxis=dict(tickangle=-30))
        tema.tampilkan(fig, 430)
    with kanan:
        fig = px.bar(nas, x="nama_komoditas", y="koef_variasi_pct", color="fase_mbg", barmode="group",
                     color_discrete_map=tema.WARNA_FASE, category_orders={"fase_mbg": URUT_FASE},
                     labels={"nama_komoditas": "", "koef_variasi_pct": "Koefisien variasi (%)", "fase_mbg": "Fase"})
        fig.update_traces(hovertemplate="<b>%{x}</b><br>%{y:.2f}%<extra>%{fullData.name}</extra>")
        fig.update_layout(title="Volatilitas harga nasional per fase", xaxis=dict(tickangle=-30))
        tema.tampilkan(fig, 430)
    tema.catatan("Koefisien variasi = simpangan baku dibagi rata-rata. Angka yang tinggi berarti harga sering "
                 "naik-turun dalam fase tersebut.")


def _sppg(d):
    tema.judul_bagian("Perkembangan jumlah SPPG", "SPPG = Satuan Pelayanan Pemenuhan Gizi, dapur penyedia makanan MBG")
    sp = d["v_sppg_snapshot"]
    kiri, kanan = st.columns([1, 1.2])
    with kiri:
        nas = sp[sp["level_wilayah"] == "nasional"].sort_values("tanggal_snapshot")
        fig = go.Figure(go.Scatter(
            x=nas["tanggal_snapshot"], y=nas["jumlah_sppg"], mode="lines+markers+text",
            text=nas["jumlah_sppg"].map(tema.angka), textposition="top left",
            line=dict(color=tema.HIJAU["daun"], width=3), marker=dict(size=9, color=tema.HIJAU["hutan"]),
            fill="tozeroy", fillcolor="rgba(149,213,178,0.30)",
            hovertemplate="%{x|%d %b %Y}<br>%{y:,.0f} SPPG<extra></extra>"))
        fig.update_xaxes(range=[nas["tanggal_snapshot"].min() - pd.Timedelta(days=40),
                                nas["tanggal_snapshot"].max() + pd.Timedelta(days=40)])
        fig.update_yaxes(range=[0, nas["jumlah_sppg"].max() * 1.15])
        fig.update_layout(title="Jumlah SPPG nasional", yaxis_title="SPPG")
        tema.tampilkan(fig, 420)
    with kanan:
        prov = sp[sp["level_wilayah"] == "provinsi"]
        jml = prov.groupby("tanggal_snapshot")["wilayah_key"].count()
        lengkap = jml[jml >= 30]
        tgl = lengkap.index.max() if len(lengkap) else prov["tanggal_snapshot"].max()
        p = prov[prov["tanggal_snapshot"] == tgl].sort_values("jumlah_sppg")
        fig = px.bar(p, x="jumlah_sppg", y="nama_wilayah", orientation="h", color="pulau",
                     color_discrete_sequence=tema.URUTAN_WARNA,
                     labels={"jumlah_sppg": "Jumlah SPPG", "nama_wilayah": "", "pulau": "Pulau"})
        fig.update_traces(hovertemplate="<b>%{y}</b><br>%{x:,.0f} SPPG<extra>%{fullData.name}</extra>")
        fig.update_layout(title="SPPG per provinsi, %s" % tema.tanggal_id(tgl),
                          yaxis=dict(tickfont=dict(size=10), categoryorder="total ascending"),
                          legend=dict(font=dict(size=11)))
        tema.tampilkan(fig, 640)


def _kuartil(d):
    tema.judul_bagian("Jumlah SPPG dan kenaikan harga (BQ-02)",
                      "Provinsi dibagi 4 kelompok (kuartil) menurut jumlah SPPG: K1 paling sedikit, K4 paling banyak.")
    sv = d["v_harga_vs_sppg_provinsi"]
    kom_semua = data.daftar_komoditas(d)
    pilih = st.multiselect("Komoditas", kom_semua,
                           default=[k for k in ["Beras", "Telur Ayam", "Daging Ayam", "Cabai Rawit"] if k in kom_semua],
                           key="mbg_kom")
    if not pilih:
        st.info("Pilih minimal satu komoditas.")
        return
    s = sv[sv["nama_komoditas"].isin(pilih)].copy()
    s["kuartil"] = "K" + s["kuartil_sppg"].astype(int).astype(str)
    rata = s.groupby(["kuartil", "nama_komoditas"], as_index=False)["perubahan_yoy_pct"].mean()

    kiri, kanan = st.columns(2)
    with kiri:
        fig = px.bar(rata, x="kuartil", y="perubahan_yoy_pct", color="nama_komoditas", barmode="group",
                     color_discrete_map=tema.WARNA_KOMODITAS, category_orders={"kuartil": ["K1", "K2", "K3", "K4"]},
                     labels={"kuartil": "Kuartil jumlah SPPG", "perubahan_yoy_pct": "Rata-rata kenaikan tahunan (%)",
                             "nama_komoditas": "Komoditas"})
        fig.update_traces(hovertemplate="%{x}<br>%{y:.2f}%<extra>%{fullData.name}</extra>")
        fig.update_layout(title="Kenaikan harga menurut kuartil SPPG")
        tema.tampilkan(fig, 430)
    with kanan:
        fig = go.Figure()
        hasil = []
        for k in pilih:
            g = s[s["nama_komoditas"] == k].dropna(subset=["jumlah_sppg", "perubahan_yoy_pct"])
            if len(g) < 3:
                continue
            warna = tema.WARNA_KOMODITAS.get(k, tema.HIJAU["daun"])
            fig.add_trace(go.Scatter(x=g["jumlah_sppg"], y=g["perubahan_yoy_pct"], mode="markers", name=k,
                                     marker=dict(color=warna, size=8, opacity=0.8,
                                                 line=dict(width=0.5, color="#FFFFFF")),
                                     text=g["provinsi"],
                                     hovertemplate="<b>%{text}</b><br>%{x:,.0f} SPPG<br>%{y:.2f}%<extra>" + k + "</extra>"))
            a, b = np.polyfit(g["jumlah_sppg"], g["perubahan_yoy_pct"], 1)
            xs = np.linspace(g["jumlah_sppg"].min(), g["jumlah_sppg"].max(), 20)
            fig.add_trace(go.Scatter(x=xs, y=a * xs + b, mode="lines", showlegend=False, hoverinfo="skip",
                                     line=dict(color=warna, width=2, dash="dot")))
            hasil.append((k, g["jumlah_sppg"].corr(g["perubahan_yoy_pct"]), len(g)))
        fig.update_layout(title="Setiap titik = satu provinsi", xaxis_title="Jumlah SPPG",
                          yaxis_title="Kenaikan tahunan (%)")
        tema.tampilkan(fig, 430)

    if hasil:
        teks = "; ".join("%s r = %s" % (k, tema.angka(r, 2)) for k, r, _ in sorted(hasil, key=lambda x: -x[1]))
        tema.temuan("Korelasi jumlah SPPG dengan kenaikan harga tahunan: %s. Nilai r mendekati 1 berarti provinsi "
                    "dengan SPPG lebih banyak cenderung mengalami kenaikan lebih tinggi; mendekati 0 berarti hampir tidak "
                    "ada hubungan. <b>Korelasi bukan bukti sebab-akibat</b>: jumlah penduduk dan cuaca juga "
                    "memengaruhi harga." % teks)


def tampil(d):
    tema.banner("Analisis", "Harga Pangan & Program MBG",
                "Apakah harga berubah setelah program Makan Bergizi Gratis berjalan, dan apakah provinsi dengan "
                "lebih banyak SPPG mengalami kenaikan lebih besar?",
                chips=["BQ-02 kuartil SPPG", "BQ-04 fase MBG", "MBG dimulai 6 Januari 2025"])
    _fase(d)
    _sppg(d)
    _kuartil(d)
