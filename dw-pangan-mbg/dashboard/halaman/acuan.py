"""Halaman Kepatuhan HAP/HET (BQ-01): wilayah dan komoditas yang harganya melewati acuan pemerintah."""
import plotly.express as px
import streamlit as st

import tema

LABEL_LEVEL = {"kab_kota": "Kabupaten/Kota", "provinsi": "Provinsi"}


def tampil(d):
    tema.banner("Analisis", "Kepatuhan terhadap HAP/HET",
                "Di mana harga pangan melewati Harga Acuan Pembelian (HAP) atau Harga Eceran Tertinggi (HET) "
                "yang ditetapkan pemerintah?",
                chips=["BQ-01", "Acuan sesuai tanggal & zona (SCD tipe 2)"])
    sa = d["v_status_acuan"]
    per = sorted(sa["periode_bulan"].unique())
    c1, c2, c3 = st.columns([1, 1, 1.4])
    with c1:
        p = st.selectbox("Periode", per[::-1], format_func=tema.periode_id, key="acuan_per")
    with c2:
        level = st.selectbox("Tingkat wilayah", list(LABEL_LEVEL), format_func=LABEL_LEVEL.get, key="acuan_level")
    with c3:
        kom_ada = sorted(sa["nama_komoditas"].unique())
        pilih = st.multiselect("Komoditas", kom_ada, default=kom_ada, key="acuan_kom")
    s = sa[(sa["periode_bulan"] == p) & (sa["level_wilayah"] == level) & (sa["nama_komoditas"].isin(pilih))]
    if s.empty:
        st.info("Tidak ada data acuan untuk pilihan ini (acuan beras baru berlaku sejak 22 Agustus 2025).")
        return
    atas = s[s["status_acuan"] == "Di atas acuan"]

    tema.baris_kartu([
        ("Pasangan wilayah–komoditas diamati", tema.angka(len(s)), "%s, %s" % (LABEL_LEVEL[level], tema.periode_id(p))),
        ("Di atas acuan", tema.angka(len(atas)), tema.persen(100 * len(atas) / len(s)) + " dari yang diamati"),
        ("Rata-rata kelebihan harga", tema.persen(atas["selisih_acuan_pct"].mean(), tanda=True) if len(atas) else "-",
         "hanya pasangan yang melewati acuan"),
        ("Wilayah terdampak", tema.angka(atas["nama_wilayah"].nunique()),
         "dari %s wilayah" % tema.angka(s["nama_wilayah"].nunique())),
    ])

    kiri, kanan = st.columns(2)
    with kiri:
        tema.judul_bagian("Porsi wilayah di atas acuan", "Per komoditas, periode terpilih")
        porsi = (s.assign(atas=s["status_acuan"] == "Di atas acuan")
                 .groupby(["nama_komoditas", "jenis_acuan"], as_index=False)["atas"].mean())
        porsi["pct"] = 100 * porsi["atas"]
        porsi = porsi.sort_values("pct")
        fig = px.bar(porsi, x="pct", y="nama_komoditas", orientation="h", color="pct",
                     color_continuous_scale=tema.SKALA_HIJAU[1:], range_x=[0, 118],
                     text=porsi["pct"].map(tema.persen), custom_data=["jenis_acuan"],
                     labels={"pct": "% wilayah di atas acuan", "nama_komoditas": ""})
        fig.update_traces(textposition="outside", cliponaxis=False,
                          hovertemplate="<b>%{y}</b> (%{customdata[0]})<br>%{x:.1f}% wilayah<extra></extra>")
        fig.update_layout(coloraxis_showscale=False)
        tema.tampilkan(fig, 400)
    with kanan:
        tema.judul_bagian("Tren dari waktu ke waktu", "Porsi wilayah di atas acuan setiap bulan (%); makin gelap makin banyak")
        semua = sa[(sa["level_wilayah"] == level) & (sa["nama_komoditas"].isin(pilih))]
        tren = (semua.assign(atas=semua["status_acuan"] == "Di atas acuan")
                .groupby(["periode_bulan", "nama_komoditas"], as_index=False)["atas"].mean())
        tren["pct"] = 100 * tren["atas"]
        m = tren.pivot_table(index="nama_komoditas", columns="periode_bulan", values="pct")
        m = m.loc[m.mean(axis=1).sort_values(ascending=False).index]
        fig = px.imshow(m, aspect="auto", color_continuous_scale=tema.SKALA_HIJAU, zmin=0, zmax=100,
                        labels={"x": "", "y": "", "color": "% wilayah"})
        fig.update_traces(hovertemplate="<b>%{y}</b><br>%{x}<br>%{z:.1f}% wilayah di atas acuan<extra></extra>")
        fig.update_layout(xaxis=dict(tickangle=-45, tickfont=dict(size=10)), margin=dict(t=20))
        tema.tampilkan(fig, 400)
        tema.catatan("Kotak kosong = acuan belum berlaku pada bulan itu.")

    tema.judul_bagian("Daftar wilayah di atas acuan", "Diurutkan dari selisih terbesar")
    tabel = (atas.sort_values("selisih_acuan_pct", ascending=False)
             [["nama_wilayah", "nama_provinsi", "nama_komoditas", "harga_rp", "jenis_acuan", "nilai_acuan_rp",
               "selisih_acuan_pct", "kesesuaian"]]
             .rename(columns={"nama_wilayah": "Wilayah", "nama_provinsi": "Provinsi", "nama_komoditas": "Komoditas",
                              "harga_rp": "Harga (Rp)", "jenis_acuan": "Jenis acuan", "nilai_acuan_rp": "Acuan (Rp)",
                              "selisih_acuan_pct": "Selisih (%)", "kesesuaian": "Kesesuaian item"}))
    batas = float(max(tabel["Selisih (%)"].max(), 1)) if len(tabel) else 1.0
    st.dataframe(
        tabel, hide_index=True, height=420,
        column_config={
            "Harga (Rp)": st.column_config.NumberColumn(format="localized"),
            "Acuan (Rp)": st.column_config.NumberColumn(format="localized"),
            "Selisih (%)": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=batas),
        },
    )
    tema.catatan("Kesesuaian item 'pendekatan' berarti nama komoditas PIHPS tidak persis sama dengan item acuan "
                 "(misalnya beras PIHPS dibandingkan dengan HET beras medium). Baca angkanya sebagai indikasi.")
