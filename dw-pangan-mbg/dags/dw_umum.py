"""Pengaturan bersama untuk semua DAG DW-PANGAN-MBG (bukan DAG; diabaikan lewat .airflowignore)."""
from datetime import timedelta

import pendulum

from etl.jadwal import hari_kerja_ke

ZONA = pendulum.timezone("Asia/Jakarta")
MULAI = pendulum.datetime(2026, 1, 1, tz=ZONA)

# Semua perintah ETL dijalankan dari folder proyek di dalam container
ETL = "cd /opt/airflow && python -m etl.run "


def args_default(retries, jeda_menit):
    return {
        "owner": "pusdatin-dw",
        "retries": retries,
        "retry_delay": timedelta(minutes=jeda_menit),
        "email_on_failure": False,   # ubah ke True setelah SMTP diatur (lihat tutorial bagian Monitoring)
        "email_on_retry": False,
    }


def hari_kerja_kedua(**context):
    """ShortCircuit: lanjut hanya pada hari kerja ke-2 bulan berjalan.
    Run manual (tombol Trigger DAG) selalu lanjut, supaya bisa dipakai saat hari ke-2 libur nasional."""
    if context["dag_run"].run_type == "manual":
        print("Run manual: pengecekan hari kerja dilewati.")
        return True
    tanggal = context["data_interval_end"].in_timezone(ZONA).date()
    urutan = hari_kerja_ke(tanggal)
    print("Tanggal %s = hari kerja ke-%s" % (tanggal, urutan))
    return urutan == 2
