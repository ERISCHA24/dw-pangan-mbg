"""Halaman Tentang: sumber data, cara kerja, dan istilah."""
import pandas as pd
import streamlit as st

import tema


def tampil(d, info):
    tema.banner("Data", "Tentang Dashboard Ini",
                "Sumber data, cara data mengalir dari sumber ke dashboard, dan arti istilah yang dipakai.")

    tema.judul_bagian("Sumber data")
    st.dataframe(pd.DataFrame([
        ("PIHPS Nasional", "Bank Indonesia", "Harga 10 komoditas di 34 provinsi dan 110 kab/kota (data utama)",
         "Bulanan"),
        ("SPPG operasional", "Badan Gizi Nasional (dikutip media)", "Jumlah SPPG nasional dan per provinsi",
         "Saat ada rilis baru"),
        ("API wilayah Indonesia", "emsifa (kode Kemendagri)", "Kode resmi kabupaten/kota", "Tahunan"),
        ("Acuan HAP/HET", "Regulasi Badan Pangan Nasional", "Batas harga acuan per komoditas dan zona",
         "Saat regulasi berubah"),
    ], columns=["Sumber", "Pemilik", "Isi", "Pembaruan"]), hide_index=True)

    tema.judul_bagian("Alur data")
    tema.temuan("File sumber → <b>ETL Python</b> (dijadwalkan Airflow) → <b>PostgreSQL dw_pangan</b> "
                "(tabel dimensi & fakta) → <b>schema mart</b> (8 view siap pakai) → dashboard ini.<br>"
                "Dashboard hanya membaca schema mart dengan akun baca-saja <b>bi_reader</b>, sehingga tidak bisa "
                "mengubah data. Bila database tidak terjangkau (misalnya di Streamlit Community Cloud), dashboard "
                "memakai <b>snapshot</b> CSV yang dibuat perintah <i>python -m etl.run snapshot</i>.")
    tema.baris_kartu([
        ("Sumber yang dipakai sekarang", info["sumber"], "diperbarui %s" % info["waktu"]),
        ("Baris harga", tema.angka(len(d["v_harga_lengkap"])), "mart.v_harga_lengkap"),
        ("Tanggal pengamatan", tema.angka(d["v_harga_lengkap"]["tanggal"].nunique()), "hari kerja pertama tiap bulan"),
    ])

    tema.judul_bagian("Istilah")
    st.dataframe(pd.DataFrame([
        ("HAP", "Harga Acuan Pembelian: batas harga yang dijadikan patokan pemerintah untuk komoditas tertentu."),
        ("HET", "Harga Eceran Tertinggi: harga paling tinggi yang boleh dikenakan penjual eceran (beras, MinyaKita)."),
        ("Perubahan tahunan (yoy)", "Harga bulan ini dibanding bulan yang sama tahun lalu, dalam persen."),
        ("Indeks harga", "Harga dibagi harga periode pertama lalu dikali 100; memudahkan membandingkan komoditas."),
        ("Koefisien variasi", "Simpangan baku dibagi rata-rata (%). Makin besar, makin beragam/bergejolak harganya."),
        ("Kuartil SPPG", "Provinsi diurutkan menurut jumlah SPPG lalu dibagi 4 kelompok sama besar (K1–K4)."),
        ("Fase MBG", "Pra-MBG (sebelum 6 Jan 2025), MBG-2025, MBG-2026."),
        ("Korelasi (r)", "Ukuran hubungan dua angka dari −1 sampai 1. Hubungan bukan berarti sebab-akibat."),
        ("Snapshot", "Salinan isi view mart dalam bentuk file CSV pada satu waktu."),
    ], columns=["Istilah", "Arti"]), hide_index=True)
