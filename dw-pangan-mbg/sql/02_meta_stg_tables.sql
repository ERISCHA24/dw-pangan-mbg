-- =====================================================================
-- 02_meta_stg_tables.sql : tabel metadata (audit) dan staging teknis
-- =====================================================================

-- Log setiap proses ETL (satu baris per sumber per run)
CREATE TABLE IF NOT EXISTS meta.etl_log (
    log_id        BIGSERIAL PRIMARY KEY,
    batch_id      VARCHAR(40)  NOT NULL,
    source_code   VARCHAR(20)  NOT NULL,       -- PIHPS / BGN / API-WIL / REFERENSI / MART / DQ
    objek         VARCHAR(200),                -- nama file / endpoint
    raw_path      VARCHAR(300),                -- lokasi file asli di landing zone
    checksum      CHAR(64),                    -- sha256 file
    status        VARCHAR(10)  NOT NULL,       -- RUNNING / SUCCESS / SKIPPED / FAILED
    row_count     INT,
    reject_count  INT,
    pesan         TEXT,
    started_at    TIMESTAMPTZ  NOT NULL DEFAULT now(),
    finished_at   TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS ix_etl_log_checksum ON meta.etl_log (source_code, checksum);

-- Data yang ditolak saat transform (tidak dibuang diam-diam)
CREATE TABLE IF NOT EXISTS meta.reject_log (
    reject_id     BIGSERIAL PRIMARY KEY,
    batch_id      VARCHAR(40)  NOT NULL,
    source_code   VARCHAR(20)  NOT NULL,
    objek         VARCHAR(200),
    alasan        VARCHAR(120) NOT NULL,
    data_asli     TEXT,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT now()
);

-- Hasil pemeriksaan kualitas data
CREATE TABLE IF NOT EXISTS meta.dq_result (
    dq_id         BIGSERIAL PRIMARY KEY,
    batch_id      VARCHAR(40)  NOT NULL,
    nama_cek      VARCHAR(80)  NOT NULL,
    status        VARCHAR(10)  NOT NULL,       -- LULUS / PERINGATAN / GAGAL
    nilai         NUMERIC,
    keterangan    TEXT,
    checked_at    TIMESTAMPTZ  NOT NULL DEFAULT now()
);

-- Staging hasil unpivot file Excel PIHPS (dikosongkan tiap batch)
CREATE TABLE IF NOT EXISTS stg.pihps_harga (
    batch_id      VARCHAR(40)  NOT NULL,
    nama_file     VARCHAR(200) NOT NULL,
    komoditas_key INT          NOT NULL,
    wilayah_key   INT          NOT NULL,
    tanggal       DATE         NOT NULL,
    harga_teks    VARCHAR(40),
    harga_rp      DECIMAL(12,2) NOT NULL
);

-- Staging hasil API wilayah (kode Permendagri)
CREATE TABLE IF NOT EXISTS stg.wilayah_api (
    batch_id      VARCHAR(40)  NOT NULL,
    id_wilayah    VARCHAR(4)   NOT NULL,
    province_id   VARCHAR(2)   NOT NULL,
    nama          VARCHAR(80)  NOT NULL
);
