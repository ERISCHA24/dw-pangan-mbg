"""Penghubung ke Silo (object storage S3-compatible, fork MinIO dari PGSTY).

Silo dipakai untuk dua hal:
  - bucket dw-landing : landing zone, salinan asli setiap file sumber (Excel PIHPS, CSV SPPG, JSON API)
  - bucket dw-backup  : hasil pg_dump harian/mingguan/bulanan

Silo berbicara dengan protokol S3, jadi program memakai pustaka boto3 (pustaka resmi AWS untuk S3).
Bila SILO_ENDPOINT kosong, fungsi aktif() bernilai False dan ETL hanya menyimpan landing di folder lokal.

Perintah terminal:
    python -m etl.silo cek                                   # uji koneksi, buat bucket, tampilkan isinya
    python -m etl.silo unggah dw-backup data/backup/x.dump harian/x.dump
    python -m etl.silo rotasi dw-backup harian/ 7            # simpan 7 file terbaru di awalan harian/
    python -m etl.silo daftar dw-landing pihps/
    python -m etl.silo ambil dw-backup harian/dw_pangan_20261211.dump data/backup/pulih.dump   # untuk restore
"""
import sys
from pathlib import Path

from . import config

_klien = None


def aktif():
    return bool(config.SILO_ENDPOINT)


def klien():
    """Membuat koneksi S3 ke Silo (sekali saja, lalu dipakai ulang)."""
    global _klien
    if _klien is None:
        import boto3
        from botocore.config import Config

        _klien = boto3.client(
            "s3",
            endpoint_url=config.SILO_ENDPOINT,
            aws_access_key_id=config.SILO_ACCESS_KEY,
            aws_secret_access_key=config.SILO_SECRET_KEY,
            region_name="us-east-1",                       # Silo/MinIO menerima region apa pun; ini bawaan
            config=Config(signature_version="s3v4",
                          s3={"addressing_style": "path"},  # alamat bucket di path: http://silo:9000/<bucket>/
                          connect_timeout=5, retries={"max_attempts": 3}),
        )
    return _klien


def pastikan_bucket(nama):
    """Membuat bucket bila belum ada."""
    from botocore.exceptions import ClientError

    s3 = klien()
    try:
        s3.head_bucket(Bucket=nama)
        return False
    except ClientError:
        s3.create_bucket(Bucket=nama)
        return True


def unggah_file(path, bucket, key):
    """Mengunggah satu file. Mengembalikan alamat s3://bucket/key."""
    try:
        pastikan_bucket(bucket)
        klien().upload_file(str(path), bucket, key)
    except Exception as e:
        raise RuntimeError("Gagal mengunggah %s ke Silo (%s/%s): %s" % (path, bucket, key, e)) from e
    return "s3://%s/%s" % (bucket, key)


def ambil(bucket, key, tujuan):
    """Mengunduh satu objek dari Silo ke file lokal (dipakai saat memulihkan backup)."""
    Path(tujuan).parent.mkdir(parents=True, exist_ok=True)
    klien().download_file(bucket, key, str(tujuan))
    return tujuan


def daftar(bucket, awalan=""):
    """Daftar objek [(key, ukuran_byte, waktu_ubah)] di bucket, terurut menurut key."""
    hasil = []
    for halaman in klien().get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=awalan):
        for o in halaman.get("Contents", []):
            hasil.append((o["Key"], o["Size"], o["LastModified"]))
    return sorted(hasil)


def rotasi(bucket, awalan, simpan):
    """Menyimpan `simpan` tanggal terbaru di bawah `awalan`, menghapus sisanya.
    Tanggal dibaca dari nama file berpola *_YYYYMMDD.* (seperti dw_pangan_20261211.dump)."""
    import re

    objek = daftar(bucket, awalan)
    tanggal = sorted({m.group(1) for k, _, _ in objek for m in [re.search(r"_(\d{8})\.", k)] if m}, reverse=True)
    buang = set(tanggal[simpan:])
    terhapus = []
    for k, _, _ in objek:
        m = re.search(r"_(\d{8})\.", k)
        if m and m.group(1) in buang:
            klien().delete_object(Bucket=bucket, Key=k)
            terhapus.append(k)
    return terhapus


def _cek():
    if not aktif():
        print("SILO_ENDPOINT kosong: Silo tidak dipakai, landing hanya di folder lokal.")
        return 1
    print("Endpoint Silo :", config.SILO_ENDPOINT)
    for b in (config.SILO_BUCKET_LANDING, config.SILO_BUCKET_BACKUP):
        baru = pastikan_bucket(b)
        isi = daftar(b)
        print("OK  bucket %-12s %s, %d objek, %.1f KB" % (b, "dibuat" if baru else "sudah ada", len(isi),
                                                          sum(s for _, s, _ in isi) / 1024))
    return 0


def main(argv):
    if not argv or argv[0] == "cek":
        return _cek()
    if not aktif():
        print("SILO_ENDPOINT kosong: isi SILO_ENDPOINT, SILO_ACCESS_KEY, SILO_SECRET_KEY terlebih dahulu.")
        return 1
    perintah = argv[0]
    if perintah == "unggah" and len(argv) >= 3:
        key = argv[3] if len(argv) > 3 else Path(argv[2]).name
        print("OK  unggah ->", unggah_file(argv[2], argv[1], key))
        return 0
    if perintah == "ambil" and len(argv) == 4:
        print("OK  unduh ->", ambil(argv[1], argv[2], argv[3]))
        return 0
    if perintah == "rotasi" and len(argv) == 4:
        for k in rotasi(argv[1], argv[2], int(argv[3])):
            print("hapus cadangan lama s3://%s/%s" % (argv[1], k))
        return 0
    if perintah == "daftar" and len(argv) >= 2:
        for k, s, t in daftar(argv[1], argv[2] if len(argv) > 2 else ""):
            print("%-60s %10d  %s" % (k, s, t.astimezone().strftime("%Y-%m-%d %H:%M")))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
