"""Halaman Disparitas Wilayah (BQ-05): seberapa jauh harga antarprovinsi dan antarpulau berbeda."""
import plotly.express as px
import streamlit as st

import data
import tema


def tampil(d):
    tema.banner("Analisis", "Disparitas Harga Antarwilayah",
                "Provinsi mana yang paling mahal atau paling murah, dan apakah jarak harganya makin lebar?",
                chips=["BQ-05", "34 provinsi", "7 kelompok pulau"])
    hl = d["v_harga_lengkap"]
    per = data.daftar_periode(d)
    c1, c2 = st.columns(2)
    with c1:
        kom = st.selectbox("Komoditas", data.daftar_komoditas(d), key="wil_kom")
    with c2:
        p = st.selectbox("Periode", per[::-1], format_func=tema.periode_id, key="wil_per")

    prov = hl[(hl["level_wilayah"] == "provinsi") & (hl["nama_komoditas"] == kom) & (hl["periode_bulan"] == p)]
    nas = hl[(hl["level_wilayah"] == "nasional") & (hl["nama_komoditas"] == kom) & (hl["periode_bulan"] == p)]
    if prov.empty:
        st.info("Tidak ada data provinsi untuk pilihan ini.")
        return
    h_nas = nas["harga_rp"].iloc[0] if len(nas) else prov["harga_rp"].mean()
    mahal = prov.loc[prov["harga_rp"].idxmax()]
    murah = prov.loc[prov["harga_rp"].idxmin()]
    cv = 100 * prov["harga_rp"].std() / prov["harga_rp"].mean()
    tema.baris_kartu([
        ("Harga nasional", tema.rupiah(h_nas), "%s, %s" % (kom, tema.periode_id(p))),
        ("Provinsi termahal", tema.rupiah(mahal["harga_rp"]), mahal["nama_wilayah"]),
        ("Provinsi termurah", tema.rupiah(murah["harga_rp"]), murah["nama_wilayah"]),
        ("Selisih termahal–termurah", tema.persen(100 * (mahal["harga_rp"] / murah["harga_rp"] - 1)),
         "koefisien variasi %s" % tema.persen(cv)),
    ])

    kiri, kanan = st.columns([1.15, 1])
    with kiri:
        tema.judul_bagian("Harga per provinsi", "Garis tegak = harga nasional")
        urut = prov.sort_values("harga_rp")
        fig = px.bar(urut, x="harga_rp", y="nama_wilayah", orientation="h", color="harga_rp",
                     color_continuous_scale=tema.SKALA_HIJAU[1:], custom_data=["pulau"],
                     labels={"harga_rp": "Harga (Rp)", "nama_wilayah": ""})
        fig.update_traces(hovertemplate="<b>%{y}</b> (%{customdata[0]})<br>Rp%{x:,.0f}<extra></extra>")
        fig.add_vline(x=h_nas, line_dash="dash", line_color=tema.HIJAU["hutan"], line_width=1.2)
        fig.update_layout(coloraxis_showscale=False, yaxis=dict(tickfont=dict(size=11)))
        tema.tampilkan(fig, 760)
    with kanan:
        tema.judul_bagian("Sebaran harga kab/kota per pulau", "Kotak = 50% kab/kota di tengah; garis = median")
        kab = hl[(hl["level_wilayah"] == "kab_kota") & (hl["nama_komoditas"] == kom) & (hl["periode_bulan"] == p)]
        urutan_pulau = kab.groupby("pulau")["harga_rp"].median().sort_values().index.tolist()
        fig = px.box(kab, x="pulau", y="harga_rp", color="pulau", points="all",
                     category_orders={"pulau": urutan_pulau},
                     color_discrete_sequence=tema.URUTAN_WARNA, hover_name="nama_wilayah",
                     labels={"pulau": "", "harga_rp": "Harga (Rp)"})
        fig.update_layout(showlegend=False)
        fig.update_traces(marker=dict(size=5, opacity=0.7))
        tema.tampilkan(fig, 360)

        tema.judul_bagian("Lebar disparitas dari waktu ke waktu",
                          "Koefisien variasi antarprovinsi: makin tinggi, makin timpang")
        dis = d["v_disparitas_provinsi"]
        dis = dis[dis["nama_komoditas"] == kom].sort_values("periode_bulan")
        fig = px.area(dis, x="periode_bulan", y="koef_variasi_antarprov_pct",
                      labels={"periode_bulan": "", "koef_variasi_antarprov_pct": "Koefisien variasi (%)"})
        fig.update_traces(line=dict(color=tema.HIJAU["daun"], width=2), fillcolor="rgba(82,183,136,0.25)",
                          hovertemplate="%{x}<br>%{y:.2f}%<extra></extra>")
        tema.tampilkan(fig, 330)

    tema.judul_bagian("Peta panas harga provinsi", "Harga provinsi dibanding nasional pada bulan yang sama "
                      "(100 = sama dengan nasional). Hijau tua = jauh lebih mahal.")
    semua = hl[(hl["nama_komoditas"] == kom) & (hl["level_wilayah"].isin(["provinsi", "nasional"]))]
    acuan_nas = semua[semua["level_wilayah"] == "nasional"].set_index("periode_bulan")["harga_rp"]
    pv = semua[semua["level_wilayah"] == "provinsi"].copy()
    pv["rasio"] = 100 * pv["harga_rp"] / pv["periode_bulan"].map(acuan_nas)
    matriks = pv.pivot_table(index="nama_wilayah", columns="periode_bulan", values="rasio")
    matriks = matriks.loc[matriks.mean(axis=1).sort_values(ascending=False).index]
    fig = px.imshow(matriks, aspect="auto", color_continuous_scale=tema.SKALA_HIJAU,
                    labels={"x": "", "y": "", "color": "% nasional"})
    fig.update_traces(hovertemplate="<b>%{y}</b><br>%{x}<br>%{z:.1f}% dari harga nasional<extra></extra>")
    fig.update_layout(yaxis=dict(tickfont=dict(size=11)), xaxis=dict(tickangle=-45))
    tema.tampilkan(fig, 820)
