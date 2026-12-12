"""Lapisan data dashboard: membaca 8 view schema mart.

Dua sumber data:
1. database  : langsung ke PostgreSQL memakai akun baca-saja bi_reader (DW_DSN)  -> data selalu terbaru
2. snapshot  : file dashboard/snapshot/*.csv.gz hasil `python -m etl.run snapshot`
               (dipakai di Streamlit Community Cloud, karena database ada di laptop/server sendiri)

Variabel DASHBOARD_SUMBER memilih sumbernya: "db", "snapshot", atau "auto" (bawaan: coba database,
bila gagal pakai snapshot).
"""
import json
import os
from pathlib import Path

import pandas as pd
import streamlit as st

FOLDER_SNAPSHOT = Path(__file__).resolve().parent / "snapshot"
VIEW = ["v_harga_lengkap", "v_harga_yoy", "v_status_acuan", "v_ringkasan_fase",
        "v_disparitas_provinsi", "v_kelengkapan", "v_harga_vs_sppg_provinsi", "v_sppg_snapshot"]
KOLOM_TANGGAL = ("tanggal", "tanggal_snapshot")
TANGGAL_MULAI_MBG = pd.Timestamp("2025-01-06")


def _dsn():
    # Di Streamlit Community Cloud, isian Secrets tingkat atas (DW_DSN = "...") juga tersedia
    # sebagai environment variable, jadi cukup dibaca dengan os.getenv.
    return os.getenv("DW_DSN") or None


def _rapikan(df):
    """Menyamakan tipe data dari kedua sumber: tanggal jadi datetime, angka jadi float, teks dirapikan."""
    for c in df.columns:
        if c in KOLOM_TANGGAL:
            df[c] = pd.to_datetime(df[c])
        elif c == "kode_kemendagri":
            kode = pd.to_numeric(df[c], errors="coerce").astype("Int64").astype(str)
            df[c] = kode.replace("<NA>", "")
        elif c == "periode_bulan":
            df[c] = df[c].astype(str).str.strip()
        elif df[c].dtype == object:
            contoh = df[c].dropna().head(1).tolist()
            if contoh and not isinstance(contoh[0], (str, bool)):      # Decimal dari psycopg2
                df[c] = pd.to_numeric(df[c], errors="coerce")
    if "is_prioritas_mbg" in df.columns:
        df["is_prioritas_mbg"] = df["is_prioritas_mbg"].astype(str).str.lower().isin(["true", "t", "1"])
    return df


def _dari_db(dsn):
    import psycopg2                      # di-import di sini agar mode snapshot tidak membutuhkan driver

    hasil = {}
    conn = psycopg2.connect(dsn, connect_timeout=5)
    try:
        with conn.cursor() as cur:
            for v in VIEW:
                cur.execute("SELECT * FROM mart.%s" % v)
                kolom = [d[0] for d in cur.description]
                hasil[v] = _rapikan(pd.DataFrame(cur.fetchall(), columns=kolom))
    finally:
        conn.close()
    return hasil


def _dari_snapshot():
    hasil = {}
    for v in VIEW:
        path = FOLDER_SNAPSHOT / ("%s.csv.gz" % v)
        if not path.exists():
            raise FileNotFoundError("Snapshot %s tidak ditemukan. Jalankan: python -m etl.run snapshot" % path.name)
        hasil[v] = _rapikan(pd.read_csv(path, compression="gzip"))
    return hasil


@st.cache_data(ttl=900, show_spinner="Memuat data dari data warehouse...")
def muat_semua():
    """Mengembalikan (dict nama_view -> DataFrame, info sumber). Hasil disimpan di cache 15 menit."""
    mode = os.getenv("DASHBOARD_SUMBER", "auto").lower()
    dsn = _dsn()
    pesan = ""
    if mode in ("auto", "db") and dsn:
        try:
            data = _dari_db(dsn)
            waktu = pd.Timestamp.now(tz="Asia/Jakarta").strftime("%d-%m-%Y %H:%M")
            return data, {"sumber": "Database (live)", "waktu": waktu + " WIB", "pesan": ""}
        except Exception as e:                     # database mati / kata sandi salah -> pakai snapshot
            if mode == "db":
                raise
            pesan = "Database tidak bisa dihubungi (%s). Dashboard memakai snapshot." % type(e).__name__
    data = _dari_snapshot()
    waktu = "-"
    info_path = FOLDER_SNAPSHOT / "_info.json"
    if info_path.exists():
        waktu = json.loads(info_path.read_text(encoding="utf-8")).get("dibuat", "-")
    return data, {"sumber": "Snapshot CSV", "waktu": waktu, "pesan": pesan}


# ---------------------------------------------------------------------------
# Fungsi bantu yang dipakai beberapa halaman
# ---------------------------------------------------------------------------
def daftar_komoditas(d):
    return sorted(d["v_harga_lengkap"]["nama_komoditas"].unique().tolist())


def daftar_periode(d):
    return sorted(d["v_harga_lengkap"]["periode_bulan"].unique().tolist())


def periode_terbaru(d):
    return daftar_periode(d)[-1]


def indeks_harga(df, kolom_grup="nama_komoditas"):
    """Indeks harga: harga periode pertama = 100. Membuat komoditas yang harganya beda jauh bisa dibandingkan."""
    df = df.sort_values("tanggal").copy()
    awal = df.groupby(kolom_grup)["harga_rp"].transform("first")
    df["indeks"] = 100 * df["harga_rp"] / awal
    return df
