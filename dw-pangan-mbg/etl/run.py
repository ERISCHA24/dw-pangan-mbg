"""Titik masuk ETL dari terminal.

Contoh (dari folder proyek, atau di dalam container Airflow /opt/airflow):
    python -m etl.run init          # buat schema & tabel
    python -m etl.run referensi     # muat file Excel referensi (dimensi)
    python -m etl.run wilayah-api   # isi kode wilayah dari API (pakai --offline untuk cache)
    python -m etl.run pihps         # muat file Excel PIHPS dari data/inbox/pihps
    python -m etl.run sppg          # muat CSV SPPG dari data/inbox/sppg
    python -m etl.run mart          # buat/perbarui view mart + hak akses
    python -m etl.run dq            # cek kualitas data
    python -m etl.run validasi      # bandingkan dengan angka acuan dokumen desain
    python -m etl.run full          # semua langkah di atas berurutan
    python -m etl.run inspect data/inbox/pihps/pihps_beras.xlsx   # lihat hasil deteksi format Excel
    python -m etl.run cek-jadwal    # apakah hari ini hari kerja ke-2 (dipakai DAG PIHPS)
    python -m etl.run snapshot      # ekspor 8 view mart ke dashboard/snapshot (untuk dashboard Streamlit)
"""
import argparse
import sys

from . import config, db, jobs, quality


def validasi():
    with db.connect() as conn:
        with open(config.SQL_DIR / "90_validasi.sql", encoding="utf-8") as f:
            rows = db.fetchall(conn, f.read())
    beda = 0
    print("%-32s %14s %14s  %s" % ("objek", "aktual", "harapan", "status"))
    for objek, aktual, harapan, status in rows:
        print("%-32s %14s %14s  %s" % (objek, aktual, harapan if harapan is not None else "-", status))
        beda += status == "BEDA"
    return beda


def inspect(path):
    from .transform.pihps import baca_excel_pihps
    info = baca_excel_pihps(path)
    print("Sheet            :", info["sheet"])
    print("Baris judul kolom:", info["baris_header"])
    print("Kolom nama       :", info["kolom_nama"])
    print("Jumlah tanggal   : %d (%s s.d. %s)" % (len(info["tanggal"]), info["tanggal"][0], info["tanggal"][-1]))
    print("Judul di atasnya :", info["judul"][:120])
    print("Jumlah wilayah   :", len(info["baris"]))
    for nomor, nama, nilai in info["baris"][:5]:
        print("  baris %-4d %-30s %s" % (nomor, nama, [v for _, v in nilai[:4]]))


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m etl.run", description="ETL DW-PANGAN-MBG")
    p.add_argument("perintah", choices=["init", "referensi", "wilayah-api", "pihps", "sppg", "mart", "dq",
                                        "validasi", "full", "inspect", "cek-jadwal",
                                        "snapshot"])
    p.add_argument("file", nargs="?", help="file Excel untuk perintah inspect")
    p.add_argument("--force", action="store_true", help="muat ulang walaupun file sama sudah pernah dimuat")
    p.add_argument("--offline", action="store_true", help="API wilayah memakai cache lokal")
    a = p.parse_args(argv)

    if a.perintah == "inspect":
        inspect(a.file); return 0
    if a.perintah == "cek-jadwal":
        from .jadwal import hari_kerja_ke
        import datetime as dt
        hari_ini = dt.date.today()
        urutan = hari_kerja_ke(hari_ini)
        if urutan is None:
            print("Hari ini %s bukan hari kerja (Sabtu/Minggu)" % hari_ini)
        else:
            print("Hari ini %s adalah hari kerja ke-%d bulan ini%s"
                  % (hari_ini, urutan, " -> jadwal muat PIHPS" if urutan == 2 else ""))
        return 0
    if a.perintah in ("init", "full"):
        jobs.job_init_db()
    if a.perintah in ("referensi", "full"):
        jobs.job_referensi(force=a.force or a.perintah == "full")
    if a.perintah in ("wilayah-api", "full"):
        jobs.job_wilayah_api(offline=a.offline)
    if a.perintah in ("pihps", "full"):
        jobs.job_pihps(force=a.force)
    if a.perintah in ("sppg", "full"):
        jobs.job_sppg(force=a.force)
    if a.perintah in ("mart", "full"):
        jobs.job_mart()
    if a.perintah in ("dq", "full"):
        hasil = quality.job_dq()
        if a.perintah == "dq" and any(status == "GAGAL" for _, _, status in hasil):
            print("Ada cek kualitas berstatus GAGAL -> task ditandai gagal.")
            return 1
    if a.perintah in ("snapshot", "full"):
        jobs.job_snapshot()
    if a.perintah in ("validasi", "full"):
        return 1 if validasi() else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
