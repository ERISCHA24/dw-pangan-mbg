"""LandingZoneWriter: menyimpan salinan file asli apa adanya.

1. Salinan kerja lokal  : data/landing/<sumber>/<yyyy>/<mm>/<dd>/<file>  (dibaca tahap transform)
2. Salinan permanen     : Silo, bucket dw-landing, key <sumber>/<yyyy>/<mm>/<dd>/<file>
                          (hanya bila SILO_ENDPOINT diisi)

File di landing zone tidak pernah diubah, sehingga ETL bisa diulang (reload) tanpa
mengambil ulang data dari situs sumber.
"""
import datetime as dt
import shutil
from pathlib import Path

from . import config, silo

_URI = {}          # path lokal -> alamat s3://... di Silo


def _sub(sumber, tanggal=None):
    t = tanggal or dt.date.today()
    return "%s/%04d/%02d/%02d" % (sumber, t.year, t.month, t.day)


def landing_dir(sumber, tanggal=None):
    d = config.LANDING / _sub(sumber, tanggal)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _ke_silo(tujuan, sumber):
    if silo.aktif():
        key = "%s/%s" % (_sub(sumber), tujuan.name)
        _URI[str(tujuan)] = silo.unggah_file(tujuan, config.SILO_BUCKET_LANDING, key)


def simpan_file(path, sumber):
    """Menyalin file sumber ke landing zone (lokal + Silo), mengembalikan path lokal."""
    path = Path(path)
    tujuan = landing_dir(sumber) / path.name
    shutil.copy2(path, tujuan)
    _ke_silo(tujuan, sumber)
    return tujuan


def simpan_bytes(data, nama_file, sumber):
    tujuan = landing_dir(sumber) / nama_file
    tujuan.write_bytes(data)
    _ke_silo(tujuan, sumber)
    return tujuan


def uri(path):
    """Alamat yang dicatat di meta.etl_log.raw_path: s3://dw-landing/... bila ada di Silo, selain itu path lokal."""
    return _URI.get(str(path), str(path))
