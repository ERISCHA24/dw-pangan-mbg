"""Halaman Unduh Data (BQ-08): dataset panel wilayah x komoditas x bulan untuk penelitian."""
import streamlit as st

import data
import tema

LABEL_LEVEL = {"nasional": "Nasional", "provinsi": "Provinsi", "kab_kota": "Kabupaten/Kota"}
KOLOM = ["periode_bulan", "tanggal", "tahun", "bulan", "fase_mbg", "hari_sejak_mbg", "wilayah_key", "kode_kemendagri",
         "nama_wilayah", "level_wilayah", "nama_provinsi", "pulau", "komoditas_key", "nama_komoditas",
         "is_prioritas_mbg", "satuan_standar", "harga_rp"]


def tampil(d):
    tema.banner("Data", "Unduh Dataset Panel",
                "Ambil data harga yang sudah bersih (wilayah × komoditas × bulan) untuk analisis lanjutan di "
                "Excel, SPSS, R, atau Python.", chips=["BQ-08", "Format CSV"])
    hl = d["v_harga_lengkap"]
    per = data.daftar_periode(d)
    c1, c2, c3 = st.columns(3)
    with c1:
        kom = st.multiselect("Komoditas", data.daftar_komoditas(d), default=data.daftar_komoditas(d), key="unduh_kom")
    with c2:
        level = st.multiselect("Tingkat wilayah", list(LABEL_LEVEL), default=list(LABEL_LEVEL),
                               format_func=LABEL_LEVEL.get, key="unduh_level")
    with c3:
        provinsi = st.multiselect("Provinsi (kosongkan = semua)", sorted(hl["nama_provinsi"].dropna().unique()),
                                  key="unduh_prov")
    rentang = st.select_slider("Rentang periode", options=per, value=(per[0], per[-1]),
                               format_func=tema.periode_id, key="unduh_rentang")

    sub = hl[hl["nama_komoditas"].isin(kom) & hl["level_wilayah"].isin(level)
             & (hl["periode_bulan"] >= rentang[0]) & (hl["periode_bulan"] <= rentang[1])]
    if provinsi:
        sub = sub[sub["nama_provinsi"].isin(provinsi) | (sub["level_wilayah"] == "nasional")]
    sub = sub[KOLOM].sort_values(["wilayah_key", "komoditas_key", "periode_bulan"])

    tema.baris_kartu([
        ("Baris terpilih", tema.angka(len(sub)), "dari %s baris" % tema.angka(len(hl))),
        ("Wilayah", tema.angka(sub["wilayah_key"].nunique()), ""),
        ("Komoditas", tema.angka(sub["nama_komoditas"].nunique()), ""),
        ("Periode", tema.angka(sub["periode_bulan"].nunique()),
         "%s – %s" % (tema.periode_id(rentang[0]), tema.periode_id(rentang[1]))),
    ])
    tema.judul_bagian("Pratinjau 200 baris pertama")
    tampil_df = sub.head(200).assign(tanggal=lambda x: x["tanggal"].dt.strftime("%Y-%m-%d"))
    st.dataframe(tampil_df, hide_index=True, height=360,
                 column_config={"harga_rp": st.column_config.NumberColumn("harga_rp", format="localized")})

    csv = sub.assign(tanggal=sub["tanggal"].dt.strftime("%Y-%m-%d")).to_csv(index=False).encode("utf-8-sig")
    st.download_button("Unduh CSV (%s baris)" % tema.angka(len(sub)), data=csv,
                       file_name="dw_pangan_mbg_panel_%s_%s.csv" % rentang, mime="text/csv",
                       icon=":material/download:", type="primary", disabled=sub.empty)
    tema.catatan("File memakai pemisah koma dan titik sebagai desimal. Di Excel berbahasa Indonesia, buka lewat "
                 "Data → From Text/CSV lalu pilih pemisah koma.")
