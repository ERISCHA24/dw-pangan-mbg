-- =====================================================================
-- DW-PANGAN-MBG : membuat role dan database di PostgreSQL Laragon (SEKALI saja)
--
-- Jalankan dari Terminal Laragon, di folder proyek, sebagai superuser postgres:
--   psql -U postgres -h 127.0.0.1 -v etl_pw=SANDI_ETL -v bi_pw=SANDI_BI -v af_pw=SANDI_AIRFLOW -f sql/00_init_laragon.sql
-- Nilai SANDI_* harus sama dengan DW_ETL_PASSWORD, DW_BI_PASSWORD, AIRFLOW_DB_PASSWORD di file .env
-- =====================================================================
\set ON_ERROR_STOP on

-- 1. Role (akun login)
CREATE ROLE etl_writer LOGIN PASSWORD :'etl_pw';   -- pemilik dw_pangan, dipakai ETL dan backup
CREATE ROLE bi_reader  LOGIN PASSWORD :'bi_pw';    -- baca-saja schema mart, dipakai dashboard
CREATE ROLE airflow    LOGIN PASSWORD :'af_pw';    -- database metadata Airflow

-- 2. Database
CREATE DATABASE dw_pangan OWNER etl_writer ENCODING 'UTF8' TEMPLATE template0;
CREATE DATABASE airflow   OWNER airflow    ENCODING 'UTF8' TEMPLATE template0;

-- 3. Hak sambung: hanya pemilik dan bi_reader yang boleh masuk ke dw_pangan
REVOKE ALL ON DATABASE dw_pangan FROM PUBLIC;
GRANT CONNECT ON DATABASE dw_pangan TO bi_reader;
REVOKE ALL ON DATABASE airflow FROM PUBLIC;

\echo 'Role etl_writer, bi_reader, airflow dan database dw_pangan, airflow selesai dibuat.'
