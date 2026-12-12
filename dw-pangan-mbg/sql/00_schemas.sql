-- =====================================================================
-- 00_schemas.sql : membuat schema pendukung DW-PANGAN-MBG
-- Tabel inti DW (dimensi & fakta) tetap di schema public, sama seperti
-- file dw_harga_pangan_pihps.sql, agar kedua jalur (ETL dan jalur cepat)
-- menghasilkan nama tabel yang identik.
-- =====================================================================
CREATE SCHEMA IF NOT EXISTS stg;    -- staging: data hasil parsing sebelum masuk DW
CREATE SCHEMA IF NOT EXISTS meta;   -- metadata: log ETL, data ditolak, hasil cek kualitas
CREATE SCHEMA IF NOT EXISTS mart;   -- view siap pakai untuk dashboard dan analis
