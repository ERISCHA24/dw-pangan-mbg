"""Halaman Kualitas Data (BQ-07): seberapa lengkap data harga untuk setiap wilayah dan komoditas."""
import plotly.express as px
import streamlit as st

import tema

LABEL_LEVEL = {"nasional": "Nasional", "provinsi": "Provinsi", "kab_kota": "Kabupaten/Kota"}


def tampil(d):
    tema.banner("Data", "Kualitas & Kelengkapan Data",
                "Seberapa lengkap harga yang tercatat? Sel kosong ('-') di file PIHPS tidak dimuat dan "
                "dicatat di meta.reject_log.", chips=["BQ-07", "Batas lulus 90%"])
    kel = d["v_kelengkapan"]
    ringkas = kel.groupby("level_wilayah")[["periode_terisi", "periode_seharusnya"]].sum()
    ringkas["pct"] = 100 * ringkas["periode_terisi"] / ringkas["periode_seharusnya"]
    tema.baris_kartu([
        ("Kelengkapan %s" % LABEL_LEVEL[lv],
         tema.persen(ringkas.loc[lv, "pct"], 2) if lv in ringkas.index else "-",
         "%s dari %s sel terisi" % (tema.angka(ringkas.loc[lv, "periode_terisi"]),
                                    tema.angka(ringkas.loc[lv, "periode_seharusnya"])) if lv in ringkas.index else "")
        for lv in LABEL_LEVEL
    ] + [("Pasangan < 100%", tema.angka((kel["kelengkapan_pct"] < 100).sum()),
          "dari %s pasangan wilayah–komoditas" % tema.angka(len(kel)))])

    kiri, kanan = st.columns(2)
    with kiri:
        tema.judul_bagian("Kelengkapan per komoditas", "Kab/kota dan provinsi")
        per_kom = (kel[kel["level_wilayah"] != "nasional"]
                   .groupby(["nama_komoditas", "level_wilayah"], as_index=False)[["periode_terisi", "periode_seharusnya"]]
                   .sum())
        per_kom["pct"] = 100 * per_kom["periode_terisi"] / per_kom["periode_seharusnya"]
        per_kom["Tingkat"] = per_kom["level_wilayah"].map(LABEL_LEVEL)
        fig = px.bar(per_kom.sort_values("pct"), x="pct", y="nama_komoditas", color="Tingkat", barmode="group",
                     orientation="h", range_x=[80, 100.5],
                     color_discrete_map={"Provinsi": tema.HIJAU["daun"], "Kabupaten/Kota": tema.HIJAU["pucat"]},
                     labels={"pct": "Kelengkapan (%)", "nama_komoditas": ""})
        fig.update_traces(hovertemplate="<b>%{y}</b><br>%{x:.2f}%<extra>%{fullData.name}</extra>")
        fig.add_vline(x=90, line_dash="dash", line_color=tema.HIJAU["hutan"])
        tema.tampilkan(fig, 420)
    with kanan:
        tema.judul_bagian("Wilayah paling tidak lengkap", "20 wilayah dengan rata-rata kelengkapan terendah")
        rata = kel.groupby("nama_wilayah")["kelengkapan_pct"].mean().sort_values().head(20).index
        m = kel[kel["nama_wilayah"].isin(rata)].pivot_table(index="nama_wilayah", columns="nama_komoditas",
                                                            values="kelengkapan_pct")
        m = m.loc[[w for w in rata if w in m.index]]
        fig = px.imshow(m, aspect="auto", color_continuous_scale=tema.SKALA_HIJAU, zmin=0, zmax=100,
                        labels={"x": "", "y": "", "color": "%"})
        fig.update_traces(hovertemplate="<b>%{y}</b><br>%{x}<br>%{z:.1f}%<extra></extra>")
        fig.update_layout(xaxis=dict(tickangle=-35), yaxis=dict(tickfont=dict(size=11)))
        tema.tampilkan(fig, 420)

    tema.judul_bagian("Rincian pasangan wilayah–komoditas yang belum lengkap")
    tabel = (kel[kel["kelengkapan_pct"] < 100].sort_values(["kelengkapan_pct", "nama_wilayah"])
             [["level_wilayah", "nama_wilayah", "nama_komoditas", "periode_terisi", "periode_seharusnya",
               "kelengkapan_pct"]]
             .assign(level_wilayah=lambda x: x["level_wilayah"].map(LABEL_LEVEL))
             .rename(columns={"level_wilayah": "Tingkat", "nama_wilayah": "Wilayah", "nama_komoditas": "Komoditas",
                              "periode_terisi": "Periode terisi", "periode_seharusnya": "Seharusnya",
                              "kelengkapan_pct": "Kelengkapan (%)"}))
    st.dataframe(tabel, hide_index=True, height=380,
                 column_config={"Kelengkapan (%)": st.column_config.ProgressColumn(format="%.1f%%", min_value=0,
                                                                                   max_value=100)})
    tema.catatan("Contoh: Kota Gunung Sitoli tidak punya baris daging sapi sama sekali di file PIHPS, "
                 "sehingga kelengkapannya 0%.")
