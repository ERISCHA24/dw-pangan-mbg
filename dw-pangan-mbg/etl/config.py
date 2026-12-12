"""Konfigurasi ETL DW-PANGAN-MBG.

Semua nilai dibaca dari environment variable (diisi lewat file .env / docker-compose),
dengan nilai bawaan yang cocok untuk menjalankan ETL di dalam container Airflow.
"""
import os
from pathlib import Path

# Koneksi ke database data warehouse (format libpq / psycopg2)
DW_DSN = os.getenv("DW_DSN", "host=localhost port=5432 dbname=dw_pangan user=etl_writer password=etl_writer")

# Folder proyek di dalam container (/opt/airflow) atau folder lokal Anda
BASE_DIR = Path(os.getenv("DW_BASE_DIR", Path(__file__).resolve().parent.parent))
SQL_DIR = BASE_DIR / "sql"
DATA_DIR = Path(os.getenv("DW_DATA_DIR", BASE_DIR / "data"))

INBOX_PIHPS = DATA_DIR / "inbox" / "pihps"          # taruh 10 file Excel ekspor PIHPS di sini
INBOX_SPPG = DATA_DIR / "inbox" / "sppg"            # CSV hasil scraping SPPG
API_CACHE = DATA_DIR / "inbox" / "api_wilayah_cache"  # cadangan respons API saat offline
REFERENSI = DATA_DIR / "referensi"                  # file Excel internal (I-01, I-02)
LANDING = DATA_DIR / "landing"                      # landing zone: salinan file asli per tanggal
BACKUP = DATA_DIR / "backup"

# Silo (object storage S3-compatible): landing zone permanen dan tempat backup.
# Kosongkan SILO_ENDPOINT bila Silo tidak dipakai (landing hanya di folder lokal).
SILO_ENDPOINT = os.getenv("SILO_ENDPOINT", "")
SILO_ACCESS_KEY = os.getenv("SILO_ACCESS_KEY", "")
SILO_SECRET_KEY = os.getenv("SILO_SECRET_KEY", "")
SILO_BUCKET_LANDING = os.getenv("SILO_BUCKET_LANDING", "dw-landing")
SILO_BUCKET_BACKUP = os.getenv("SILO_BUCKET_BACKUP", "dw-backup")

# Snapshot view mart untuk dashboard Streamlit (dipakai saat dashboard tidak bisa terhubung ke database,
# misalnya ketika di-deploy ke Streamlit Community Cloud)
SNAPSHOT_DIR = Path(os.getenv("DW_SNAPSHOT_DIR", BASE_DIR / "dashboard" / "snapshot"))
VIEW_DASHBOARD = ["v_harga_lengkap", "v_harga_yoy", "v_status_acuan", "v_ringkasan_fase",
                  "v_disparitas_provinsi", "v_kelengkapan", "v_harga_vs_sppg_provinsi", "v_sppg_snapshot"]

# API wilayah (pihak ketiga)
API_WILAYAH_BASE = os.getenv("API_WILAYAH_BASE", "https://www.emsifa.com/api-wilayah-indonesia/api/")
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))
API_RETRY = int(os.getenv("API_RETRY", "3"))
API_DELAY_SEC = float(os.getenv("API_DELAY_SEC", "1"))

# Program MBG dimulai 6 Januari 2025 (dipakai untuk fase_mbg dan hari_sejak_mbg)
TANGGAL_MULAI_MBG = os.getenv("TANGGAL_MULAI_MBG", "2025-01-06")

# Kunci tetap sesuai desain (dim_level_harga dan dim_sumber)
LEVEL_HARGA_KEY = 1      # PIHPS-EXP
SUMBER_PIHPS = 1
SUMBER_BGN = 2
