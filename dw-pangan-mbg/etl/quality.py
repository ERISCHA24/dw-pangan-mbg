"""Pemeriksaan kualitas data setelah load; hasil disimpan di meta.dq_result."""
from . import db
from .logger import new_batch_id

CEK = [
    # (nama_cek, query yang menghasilkan satu angka, fungsi status)
    ("kelengkapan_nasional_pct",
     "SELECT ROUND(100.0*SUM(periode_terisi)/SUM(periode_seharusnya),2) FROM mart.v_kelengkapan WHERE level_wilayah='nasional'",
     lambda v: "LULUS" if v >= 90 else "PERINGATAN"),
    ("kelengkapan_provinsi_pct",
     "SELECT ROUND(100.0*SUM(periode_terisi)/SUM(periode_seharusnya),2) FROM mart.v_kelengkapan WHERE level_wilayah='provinsi'",
     lambda v: "LULUS" if v >= 90 else "PERINGATAN"),
    ("kelengkapan_kabkota_pct",
     "SELECT ROUND(100.0*SUM(periode_terisi)/SUM(periode_seharusnya),2) FROM mart.v_kelengkapan WHERE level_wilayah='kab_kota'",
     lambda v: "LULUS" if v >= 90 else "PERINGATAN"),
    ("harga_tidak_positif",
     "SELECT COUNT(*) FROM fact_harga_pangan WHERE harga_rp <= 0",
     lambda v: "LULUS" if v == 0 else "GAGAL"),
    ("lonjakan_lebih_50pct_vs_periode_sebelumnya",
     """SELECT COUNT(*) FROM (
          SELECT harga_rp, LAG(harga_rp) OVER (PARTITION BY wilayah_key, komoditas_key ORDER BY tanggal_key) AS sebelum
          FROM fact_harga_pangan) x
        WHERE sebelum IS NOT NULL AND ABS(harga_rp - sebelum) / sebelum > 0.5""",
     lambda v: "LULUS" if v == 0 else "PERINGATAN"),
    ("kabkota_tanpa_kode_kemendagri",
     "SELECT COUNT(*) FROM dim_wilayah WHERE level_wilayah='kab_kota' AND kode_kemendagri IS NULL",
     lambda v: "LULUS" if v == 0 else "PERINGATAN"),
    ("hari_sejak_tanggal_pengamatan_terbaru",
     "SELECT CURRENT_DATE - MAX(tanggal) FROM dim_tanggal",
     lambda v: "LULUS" if v <= 45 else "PERINGATAN"),
    ("provinsi_sppg_belum_dipetakan",
     "SELECT COUNT(DISTINCT nama_provinsi_sumber) FROM stg_sppg_provinsi WHERE nama_provinsi_sumber NOT IN (SELECT nama_provinsi_sumber FROM map_provinsi_sppg)",
     lambda v: "LULUS" if v == 0 else "PERINGATAN"),
]


def job_dq():
    batch = new_batch_id("DQ")
    hasil = []
    with db.connect() as conn:
        for nama, sql, aturan in CEK:
            v = db.fetchone(conn, sql)[0]
            v = 0 if v is None else v
            status = aturan(v)
            db.execute(conn, "INSERT INTO meta.dq_result (batch_id, nama_cek, status, nilai) VALUES (%s,%s,%s,%s)",
                       (batch, nama, status, v))
            hasil.append((nama, v, status))
    lebar = max(len(n) for n, _, _ in hasil)
    for n, v, s in hasil:
        print("%-*s  %12s  %s" % (lebar, n, v, s))
    return hasil
