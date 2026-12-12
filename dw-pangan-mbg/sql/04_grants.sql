-- =====================================================================
-- 04_grants.sql : hak akses peran (role) DW-PANGAN-MBG
-- Role etl_writer dan bi_reader dibuat oleh postgres/init/01_init.sh.
--   etl_writer : pemilik database dw_pangan, menjalankan ETL (tulis stg, public, meta, mart)
--   bi_reader  : hanya boleh membaca schema mart (dipakai Metabase / Power BI / peneliti)
-- =====================================================================
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'bi_reader') THEN
    EXECUTE 'GRANT USAGE ON SCHEMA mart TO bi_reader';
    EXECUTE 'GRANT SELECT ON ALL TABLES IN SCHEMA mart TO bi_reader';
    EXECUTE 'ALTER DEFAULT PRIVILEGES IN SCHEMA mart GRANT SELECT ON TABLES TO bi_reader';
    EXECUTE 'REVOKE ALL ON SCHEMA public FROM bi_reader';
  ELSE
    RAISE NOTICE 'Role bi_reader belum ada, lewati GRANT (normal jika dijalankan di luar Docker).';
  END IF;
END $$;
