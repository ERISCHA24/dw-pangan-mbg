-- =====================================================================
-- 01_dw_tables.sql : tabel dimensi dan fakta DW-PANGAN-MBG (schema public)
-- Struktur sama dengan dw_harga_pangan_pihps.sql + dw_data_pendukung_scraping.sql
-- Aman dijalankan berulang kali (IF NOT EXISTS).
-- =====================================================================

-- ---------- DIMENSI ----------
CREATE TABLE IF NOT EXISTS dim_tanggal (
    tanggal_key     INT          NOT NULL PRIMARY KEY,   -- YYYYMMDD
    tanggal         DATE         NOT NULL UNIQUE,
    tahun           SMALLINT     NOT NULL,
    bulan           SMALLINT     NOT NULL,
    nama_bulan      VARCHAR(10)  NOT NULL,
    kuartal         SMALLINT     NOT NULL,
    periode_bulan   CHAR(7)      NOT NULL,               -- YYYY-MM
    fase_mbg        VARCHAR(10)  NOT NULL,               -- Pra-MBG / MBG-2025 / MBG-2026
    hari_sejak_mbg  INT          NOT NULL                -- negatif = sebelum MBG (6 Jan 2025)
);

CREATE TABLE IF NOT EXISTS dim_wilayah (
    wilayah_key     INT          NOT NULL PRIMARY KEY,
    kode_bps        VARCHAR(4),
    nama_wilayah    VARCHAR(80)  NOT NULL,
    level_wilayah   VARCHAR(10)  NOT NULL,               -- nasional / provinsi / kab_kota
    tipe_kab_kota   VARCHAR(10),                         -- Kota / Kabupaten
    kode_provinsi   VARCHAR(2),
    nama_provinsi   VARCHAR(60),
    pulau           VARCHAR(30),
    kode_kemendagri VARCHAR(4),                          -- dari API wilayah
    nama_resmi_api  VARCHAR(80),                         -- dari API wilayah
    catatan_wilayah VARCHAR(120),
    zona_het_beras  SMALLINT,
    zona_hap_gula   SMALLINT
);

CREATE TABLE IF NOT EXISTS dim_komoditas (
    komoditas_key      INT         NOT NULL PRIMARY KEY,
    kode_komoditas     VARCHAR(12) NOT NULL UNIQUE,
    nama_komoditas     VARCHAR(40) NOT NULL,
    kategori           VARCHAR(30) NOT NULL,
    kelompok_menu_mbg  VARCHAR(30) NOT NULL,
    satuan_standar     VARCHAR(10) NOT NULL,
    is_prioritas_mbg   BOOLEAN     NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_level_harga (
    level_harga_key INT          NOT NULL PRIMARY KEY,
    kode_level      VARCHAR(10)  NOT NULL,
    nama_level      VARCHAR(60)  NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_sumber (
    sumber_key      INT          NOT NULL PRIMARY KEY,
    kode_sumber     VARCHAR(10)  NOT NULL,
    nama_sumber     VARCHAR(100) NOT NULL,
    instansi        VARCHAR(60)  NOT NULL,
    url             VARCHAR(200),
    metode_akses    VARCHAR(60)
);

CREATE TABLE IF NOT EXISTS dim_acuan_harga (
    acuan_key       INT           NOT NULL PRIMARY KEY,
    komoditas_key   INT           NOT NULL REFERENCES dim_komoditas(komoditas_key),
    item_acuan      VARCHAR(60)   NOT NULL,
    jenis_acuan     VARCHAR(5)    NOT NULL,   -- HAP / HET
    zona            SMALLINT,                 -- NULL = berlaku nasional
    nilai_acuan_rp  DECIMAL(12,2) NOT NULL,
    satuan          VARCHAR(10)   NOT NULL,
    dasar_hukum     VARCHAR(120)  NOT NULL,
    berlaku_mulai   DATE          NOT NULL,
    berlaku_sampai  DATE,                     -- NULL = masih berlaku (SCD 2)
    kesesuaian      VARCHAR(10)   NOT NULL,   -- langsung / pendekatan
    sumber_url      VARCHAR(250)
);

-- ---------- FAKTA ----------
CREATE TABLE IF NOT EXISTS fact_harga_pangan (
    tanggal_key     INT           NOT NULL REFERENCES dim_tanggal(tanggal_key),
    wilayah_key     INT           NOT NULL REFERENCES dim_wilayah(wilayah_key),
    komoditas_key   INT           NOT NULL REFERENCES dim_komoditas(komoditas_key),
    level_harga_key INT           NOT NULL REFERENCES dim_level_harga(level_harga_key),
    sumber_key      INT           NOT NULL REFERENCES dim_sumber(sumber_key),
    harga_rp        DECIMAL(12,2) NOT NULL,
    PRIMARY KEY (tanggal_key, wilayah_key, komoditas_key, level_harga_key, sumber_key)
);
CREATE INDEX IF NOT EXISTS ix_fact_kom_wil ON fact_harga_pangan (komoditas_key, wilayah_key);

-- ---------- DATA PENDUKUNG SPPG ----------
CREATE TABLE IF NOT EXISTS stg_sppg_provinsi (
    tanggal_snapshot     DATE         NOT NULL,
    nama_provinsi_sumber VARCHAR(60)  NOT NULL,   -- nama apa adanya dari sumber
    jumlah_sppg          INT          NOT NULL,
    sumber_url           VARCHAR(250) NOT NULL
);

CREATE TABLE IF NOT EXISTS map_provinsi_sppg (
    nama_provinsi_sumber VARCHAR(60) NOT NULL PRIMARY KEY,
    wilayah_key          INT         NOT NULL REFERENCES dim_wilayah(wilayah_key)
);

CREATE TABLE IF NOT EXISTS fact_sppg_snapshot (
    tanggal_key      INT  NOT NULL REFERENCES dim_tanggal(tanggal_key),
    wilayah_key      INT  NOT NULL REFERENCES dim_wilayah(wilayah_key),
    sumber_key       INT  NOT NULL REFERENCES dim_sumber(sumber_key),
    tanggal_snapshot DATE NOT NULL,
    jumlah_sppg      INT  NOT NULL,
    sumber_url       VARCHAR(250) NOT NULL,
    keterangan       VARCHAR(120),
    PRIMARY KEY (tanggal_key, wilayah_key, tanggal_snapshot)
);
