# DW-PANGAN-MBG

Data warehouse harga pangan strategis (PIHPS Bank Indonesia) yang dikaitkan dengan program
Makan Bergizi Gratis (jumlah SPPG BGN). Tutorial lengkap: "Tutorial DW-PANGAN-MBG dari Nol:
Laragon, Silo, Airflow, Streamlit".

## Arsitektur
| Komponen | Berjalan di | Alamat |
|---|---|---|
| PostgreSQL (dw_pangan + metadata airflow) | Laragon (Windows) | localhost:5432; dari Docker: host.docker.internal:5432 |
| Silo (object storage: landing zone + backup) | Docker | S3 API :9000, console http://localhost:9001 |
| Airflow 2.11.0 (ETL terjadwal) | Docker | http://localhost:8080 |
| Dashboard Streamlit | Docker / Streamlit Community Cloud | http://localhost:8501 |

## Isi folder
| Folder / file | Isi |
|---|---|
| docker-compose.yml, .env.example | layanan Silo, Airflow, dashboard |
| sql/00_init_laragon.sql | membuat role etl_writer, bi_reader, airflow dan database dw_pangan, airflow (sekali) |
| sql/00_schemas … 04_grants, 90_validasi | schema, tabel DW, meta & staging, 8 view mart, hak akses, validasi |
| airflow/ | Dockerfile image Airflow (+ pg_dump 18, openpyxl, boto3) |
| etl/ | program ETL Python; etl/silo.py = penghubung ke Silo |
| dags/ | 6 DAG Airflow |
| scripts/backup.sh | pg_dump -> folder lokal + bucket dw-backup di Silo, rotasi 7/4/12 |
| data/referensi/ | Excel referensi: wilayah, komoditas, sumber, acuan harga |
| data/inbox/ | file masuk: pihps/ (10 Excel), sppg/ (CSV), api_wilayah_cache/ (JSON) |
| data/landing/ | salinan kerja lokal (salinan permanen ada di bucket dw-landing) |
| contoh_data/pihps_rekonstruksi/ | 10 Excel PIHPS yang dibangun ulang dari dw_harga_pangan_pihps.sql |
| query/pertanyaan_bisnis.sql | query BQ-01 s.d. BQ-08 |
| dashboard/, .streamlit/ | dashboard Streamlit (8 halaman, hijau + Times New Roman) + snapshot data |
| jalur_cepat/ | file SQL untuk pengecekan cepat tanpa ETL |

## Perintah ringkas
```bash
# 1. Laragon: nyalakan PostgreSQL, lalu sekali saja (Terminal Laragon, di folder proyek):
psql -U postgres -h 127.0.0.1 -v etl_pw=SANDI_ETL -v bi_pw=SANDI_BI -v af_pw=SANDI_AIRFLOW -f sql/00_init_laragon.sql
# 2. Docker
cp .env.example .env            # isi kata sandi yang sama dengan langkah 1
docker compose up -d --build
# 3. ETL
cp contoh_data/pihps_rekonstruksi/*.xlsx data/inbox/pihps/
docker compose exec airflow-scheduler python -m etl.silo cek
docker compose exec airflow-scheduler python -m etl.run full
```

## Perintah ETL
`python -m etl.run {init|referensi|wilayah-api|pihps|sppg|mart|dq|snapshot|validasi|full|inspect <file>|cek-jadwal} [--force] [--offline]`

`python -m etl.silo {cek|daftar <bucket> [awalan]|unggah <bucket> <file> [key]|ambil <bucket> <key> <tujuan>|rotasi <bucket> <awalan> <jumlah>}`
