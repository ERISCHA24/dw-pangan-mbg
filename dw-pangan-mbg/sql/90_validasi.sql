-- =====================================================================
-- 90_validasi.sql : membandingkan isi DW dengan angka acuan dokumen desain
-- Jalankan setelah full load. Kolom "status" harus OK semua.
-- =====================================================================
WITH hasil AS (
  SELECT 'fact_harga_pangan'  AS objek, (SELECT COUNT(*) FROM fact_harga_pangan)  AS aktual, 47414 AS harapan
  UNION ALL SELECT 'dim_tanggal',       (SELECT COUNT(*) FROM dim_tanggal),       34
  UNION ALL SELECT 'dim_wilayah',       (SELECT COUNT(*) FROM dim_wilayah),       145
  UNION ALL SELECT 'dim_komoditas',     (SELECT COUNT(*) FROM dim_komoditas),     10
  UNION ALL SELECT 'dim_level_harga',   (SELECT COUNT(*) FROM dim_level_harga),   1
  UNION ALL SELECT 'dim_sumber',        (SELECT COUNT(*) FROM dim_sumber),        4
  UNION ALL SELECT 'dim_acuan_harga',   (SELECT COUNT(*) FROM dim_acuan_harga),   12
  UNION ALL SELECT 'stg_sppg_provinsi', (SELECT COUNT(*) FROM stg_sppg_provinsi), 53
  UNION ALL SELECT 'map_provinsi_sppg', (SELECT COUNT(*) FROM map_provinsi_sppg), 42
  UNION ALL SELECT 'fact_sppg_snapshot',(SELECT COUNT(*) FROM fact_sppg_snapshot),54
  UNION ALL SELECT 'wilayah ber-kode_kemendagri', (SELECT COUNT(*) FROM dim_wilayah WHERE kode_kemendagri IS NOT NULL), 144
  UNION ALL SELECT 'total harga (Rp) fakta', (SELECT SUM(harga_rp)::bigint FROM fact_harga_pangan), 2129678100
  UNION ALL SELECT 'mart.v_harga_yoy',  (SELECT COUNT(*) FROM mart.v_harga_yoy),  30004
  UNION ALL SELECT 'mart.v_status_acuan', (SELECT COUNT(*) FROM mart.v_status_acuan), 36473
  UNION ALL SELECT 'mart.v_harga_vs_sppg_provinsi', (SELECT COUNT(*) FROM mart.v_harga_vs_sppg_provinsi), 340
)
SELECT objek, aktual, harapan,
       CASE WHEN harapan IS NULL THEN 'INFO'
            WHEN aktual = harapan THEN 'OK' ELSE 'BEDA' END AS status
FROM hasil;
