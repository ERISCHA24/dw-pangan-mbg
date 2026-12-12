-- =====================================================================
-- 03_mart_views.sql : 7 view analisis di schema mart (menjawab BQ-01 s.d. BQ-08)
-- View = query bernama; isinya selalu mengikuti data terbaru di tabel DW.
-- =====================================================================
CREATE SCHEMA IF NOT EXISTS mart;

-- 1. tabel lebar siap dashboard
CREATE OR REPLACE VIEW mart.v_harga_lengkap AS
SELECT t.tanggal, t.periode_bulan, t.tahun, t.bulan, t.fase_mbg, t.hari_sejak_mbg,
       w.wilayah_key, w.nama_wilayah, w.level_wilayah, w.nama_provinsi, w.pulau, w.kode_kemendagri,
       k.komoditas_key, k.nama_komoditas, k.kategori, k.is_prioritas_mbg, k.satuan_standar,
       f.harga_rp
FROM fact_harga_pangan f
JOIN dim_tanggal t   ON t.tanggal_key = f.tanggal_key
JOIN dim_wilayah w   ON w.wilayah_key = f.wilayah_key
JOIN dim_komoditas k ON k.komoditas_key = f.komoditas_key;

-- 2. perubahan tahunan (yoy) pada bulan yang sama -> menghindari efek musim
CREATE OR REPLACE VIEW mart.v_harga_yoy AS
SELECT c.periode_bulan, c.wilayah_key, c.nama_wilayah, c.level_wilayah, c.nama_provinsi,
       c.komoditas_key, c.nama_komoditas, c.fase_mbg, c.harga_rp, p.harga_rp AS harga_tahun_lalu,
       ROUND(100.0 * (c.harga_rp - p.harga_rp) / p.harga_rp, 2) AS perubahan_yoy_pct
FROM mart.v_harga_lengkap c
JOIN mart.v_harga_lengkap p
  ON p.wilayah_key = c.wilayah_key AND p.komoditas_key = c.komoditas_key
 AND p.tahun = c.tahun - 1 AND p.bulan = c.bulan;

-- 3. rata-rata, volatilitas (koefisien variasi) per fase MBG
CREATE OR REPLACE VIEW mart.v_ringkasan_fase AS
SELECT wilayah_key, nama_wilayah, level_wilayah, komoditas_key, nama_komoditas, fase_mbg,
       COUNT(*) AS jumlah_periode, ROUND(AVG(harga_rp), 0) AS harga_rata2,
       MIN(harga_rp) AS harga_min, MAX(harga_rp) AS harga_maks,
       ROUND(100 * STDDEV_SAMP(harga_rp) / AVG(harga_rp), 2) AS koef_variasi_pct
FROM mart.v_harga_lengkap
GROUP BY wilayah_key, nama_wilayah, level_wilayah, komoditas_key, nama_komoditas, fase_mbg;

-- 4. status terhadap harga acuan (hanya periode setelah acuan berlaku)
CREATE OR REPLACE VIEW mart.v_status_acuan AS
SELECT h.tanggal, h.periode_bulan, h.wilayah_key, h.nama_wilayah, h.level_wilayah, h.nama_provinsi,
       h.komoditas_key, h.nama_komoditas, h.harga_rp, a.item_acuan, a.jenis_acuan,
       a.nilai_acuan_rp, a.kesesuaian,
       ROUND(100.0 * (h.harga_rp - a.nilai_acuan_rp) / a.nilai_acuan_rp, 2) AS selisih_acuan_pct,
       CASE WHEN h.harga_rp > a.nilai_acuan_rp THEN 'Di atas acuan' ELSE 'Sesuai/di bawah acuan' END AS status_acuan
FROM mart.v_harga_lengkap h
JOIN dim_wilayah w ON w.wilayah_key = h.wilayah_key
JOIN dim_acuan_harga a
  ON a.komoditas_key = h.komoditas_key
 AND h.tanggal >= a.berlaku_mulai AND (a.berlaku_sampai IS NULL OR h.tanggal <= a.berlaku_sampai)
 AND (a.zona IS NULL
      OR (h.komoditas_key = 1 AND a.zona = w.zona_het_beras)
      OR (h.komoditas_key = 9 AND a.zona = w.zona_hap_gula))
WHERE h.level_wilayah <> 'nasional' OR a.zona IS NULL;

-- 5. disparitas antarprovinsi per komoditas per periode
CREATE OR REPLACE VIEW mart.v_disparitas_provinsi AS
SELECT periode_bulan, komoditas_key, nama_komoditas, COUNT(*) AS jumlah_provinsi,
       MIN(harga_rp) AS harga_terendah, MAX(harga_rp) AS harga_tertinggi,
       ROUND(AVG(harga_rp), 0) AS harga_rata2,
       ROUND(100 * STDDEV_SAMP(harga_rp) / AVG(harga_rp), 2) AS koef_variasi_antarprov_pct
FROM mart.v_harga_lengkap
WHERE level_wilayah = 'provinsi'
GROUP BY periode_bulan, komoditas_key, nama_komoditas;

-- 6. keterkaitan jumlah SPPG (snapshot provinsi terbaru) dengan perubahan harga yoy pada bulan yang sama
CREATE OR REPLACE VIEW mart.v_harga_vs_sppg_provinsi AS
SELECT y.wilayah_key, y.nama_wilayah AS provinsi, s.jumlah_sppg,
       NTILE(4) OVER (PARTITION BY y.komoditas_key ORDER BY s.jumlah_sppg) AS kuartil_sppg,
       y.komoditas_key, y.nama_komoditas, y.harga_rp, y.harga_tahun_lalu, y.perubahan_yoy_pct
FROM mart.v_harga_yoy y
JOIN fact_sppg_snapshot s
  ON s.wilayah_key = y.wilayah_key
-- snapshot provinsi terbaru yang lengkap (minimal 30 provinsi); saat ini 8 Juni 2026
JOIN (SELECT MAX(tanggal_snapshot) AS tgl
      FROM (SELECT f.tanggal_snapshot
            FROM fact_sppg_snapshot f JOIN dim_wilayah w ON w.wilayah_key = f.wilayah_key
            WHERE w.level_wilayah = 'provinsi'
            GROUP BY f.tanggal_snapshot HAVING COUNT(*) >= 30) x) t
  ON s.tanggal_snapshot = t.tgl
WHERE y.level_wilayah = 'provinsi' AND y.periode_bulan = TO_CHAR(t.tgl, 'YYYY-MM');

-- 7. kelengkapan data per wilayah dan komoditas
CREATE OR REPLACE VIEW mart.v_kelengkapan AS
SELECT w.wilayah_key, w.nama_wilayah, w.level_wilayah, k.komoditas_key, k.nama_komoditas,
       (SELECT COUNT(*) FROM dim_tanggal) AS periode_seharusnya,
       COUNT(f.harga_rp) AS periode_terisi,
       ROUND(100.0 * COUNT(f.harga_rp) / (SELECT COUNT(*) FROM dim_tanggal), 1) AS kelengkapan_pct
FROM dim_wilayah w CROSS JOIN dim_komoditas k
LEFT JOIN fact_harga_pangan f ON f.wilayah_key = w.wilayah_key AND f.komoditas_key = k.komoditas_key
GROUP BY w.wilayah_key, w.nama_wilayah, w.level_wilayah, k.komoditas_key, k.nama_komoditas;

-- 8. jumlah SPPG per snapshot (nasional & provinsi), dipakai dashboard Streamlit
CREATE OR REPLACE VIEW mart.v_sppg_snapshot AS
SELECT s.tanggal_snapshot, w.wilayah_key, w.nama_wilayah, w.level_wilayah, w.pulau,
       s.jumlah_sppg, s.sumber_url, s.keterangan
FROM fact_sppg_snapshot s
JOIN dim_wilayah w ON w.wilayah_key = s.wilayah_key;
