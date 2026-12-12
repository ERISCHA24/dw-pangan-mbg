"""Atribut dim_tanggal (aturan T-05 dan T-06)."""
import datetime as dt

from .. import config

NAMA_BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
              "Agustus", "September", "Oktober", "November", "Desember"]


def atribut_tanggal(t):
    """date -> satu baris dim_tanggal (urutan kolom sama dengan tabel)."""
    mulai = dt.date.fromisoformat(config.TANGGAL_MULAI_MBG)
    selisih = (t - mulai).days
    fase = "Pra-MBG" if t < mulai else "MBG-%d" % t.year
    return (
        int(t.strftime("%Y%m%d")),      # tanggal_key
        t,                              # tanggal
        t.year,                         # tahun
        t.month,                        # bulan
        NAMA_BULAN[t.month - 1],        # nama_bulan
        (t.month - 1) // 3 + 1,         # kuartal
        t.strftime("%Y-%m"),            # periode_bulan
        fase,                           # fase_mbg
        selisih,                        # hari_sejak_mbg
    )
