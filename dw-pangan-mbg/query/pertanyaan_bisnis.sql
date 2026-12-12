-- =====================================================================
-- DW-PANGAN-MBG : query siap pakai untuk 8 pertanyaan bisnis (BQ-01 s.d. BQ-08)
-- Jalankan di DBeaver, pgAdmin, atau psql
-- dengan akun bi_reader. Semua query hanya membaca schema mart.
-- Semua query hanya membaca schema mart (boleh dijalankan sebagai bi_reader).
-- =====================================================================

-- BQ-01  Kab/kota & komoditas yang harganya di atas HAP/HET pada periode terbaru
SELECT nama_provinsi, nama_wilayah, nama_komoditas, harga_rp,
       jenis_acuan, nilai_acuan_rp, selisih_acuan_pct, kesesuaian
FROM mart.v_status_acuan
WHERE tanggal = (SELECT MAX(tanggal) FROM mart.v_status_acuan)
  AND level_wilayah = 'kab_kota'
  AND status_acuan = 'Di atas acuan'
ORDER BY selisih_acuan_pct DESC;

-- BQ-01b Jumlah kab/kota di atas acuan per komoditas per bulan (untuk grafik garis)
SELECT periode_bulan, nama_komoditas,
       COUNT(*) FILTER (WHERE status_acuan = 'Di atas acuan') AS kabkota_di_atas_acuan,
       COUNT(*) AS kabkota_diamati
FROM mart.v_status_acuan
WHERE level_wilayah = 'kab_kota'
GROUP BY periode_bulan, nama_komoditas
ORDER BY periode_bulan, nama_komoditas;

-- BQ-02  Kenaikan harga yoy menurut kuartil jumlah SPPG provinsi (snapshot SPPG terbaru)
SELECT kuartil_sppg,
       MIN(jumlah_sppg) AS sppg_min, MAX(jumlah_sppg) AS sppg_maks,
       COUNT(DISTINCT provinsi) AS jumlah_provinsi,
       nama_komoditas,
       ROUND(AVG(perubahan_yoy_pct), 2) AS rata2_yoy_pct
FROM mart.v_harga_vs_sppg_provinsi
GROUP BY kuartil_sppg, nama_komoditas
ORDER BY nama_komoditas, kuartil_sppg;

-- BQ-02b Korelasi jumlah SPPG dengan perubahan harga yoy per komoditas
SELECT nama_komoditas,
       ROUND(CORR(jumlah_sppg, perubahan_yoy_pct)::numeric, 3) AS korelasi_r,
       COUNT(*) AS jumlah_provinsi
FROM mart.v_harga_vs_sppg_provinsi
GROUP BY nama_komoditas
ORDER BY korelasi_r DESC;

-- BQ-03  Perubahan harga tahunan (yoy) per komoditas, tingkat nasional
SELECT periode_bulan, nama_komoditas, harga_rp, harga_tahun_lalu, perubahan_yoy_pct
FROM mart.v_harga_yoy
WHERE level_wilayah = 'nasional'
ORDER BY nama_komoditas, periode_bulan;

-- BQ-04  Rata-rata dan volatilitas harga nasional per fase MBG
SELECT nama_komoditas, fase_mbg, jumlah_periode, harga_rata2, harga_min, harga_maks, koef_variasi_pct
FROM mart.v_ringkasan_fase
WHERE level_wilayah = 'nasional'
ORDER BY nama_komoditas,
         CASE fase_mbg WHEN 'Pra-MBG' THEN 1 WHEN 'MBG-2025' THEN 2 ELSE 3 END;

-- BQ-05  Disparitas harga antarprovinsi pada periode terbaru
SELECT nama_komoditas, jumlah_provinsi, harga_terendah, harga_tertinggi, harga_rata2,
       koef_variasi_antarprov_pct
FROM mart.v_disparitas_provinsi
WHERE periode_bulan = (SELECT MAX(periode_bulan) FROM mart.v_disparitas_provinsi)
ORDER BY koef_variasi_antarprov_pct DESC;

-- BQ-05b Provinsi termahal dan termurah per komoditas pada periode terbaru
WITH terbaru AS (
  SELECT nama_komoditas, nama_wilayah, harga_rp,
         RANK() OVER (PARTITION BY nama_komoditas ORDER BY harga_rp DESC) AS r_mahal,
         RANK() OVER (PARTITION BY nama_komoditas ORDER BY harga_rp ASC)  AS r_murah
  FROM mart.v_harga_lengkap
  WHERE level_wilayah = 'provinsi'
    AND tanggal = (SELECT MAX(tanggal) FROM mart.v_harga_lengkap)
)
SELECT nama_komoditas,
       MAX(nama_wilayah) FILTER (WHERE r_mahal = 1) AS provinsi_termahal,
       MAX(harga_rp)     FILTER (WHERE r_mahal = 1) AS harga_termahal,
       MAX(nama_wilayah) FILTER (WHERE r_murah = 1) AS provinsi_termurah,
       MIN(harga_rp)     FILTER (WHERE r_murah = 1) AS harga_termurah
FROM terbaru
GROUP BY nama_komoditas
ORDER BY nama_komoditas;

-- BQ-06  Harga satu kab/kota dibanding provinsinya dan nasional
--        Contoh: Kota Banjarmasin. Ganti dengan nama kab/kota lain bila perlu.
WITH kota AS (
  SELECT nama_wilayah, nama_provinsi FROM mart.v_harga_lengkap
  WHERE nama_wilayah = 'Kota Banjarmasin' LIMIT 1
)
SELECT h.periode_bulan, h.nama_komoditas,
       MAX(h.harga_rp) FILTER (WHERE h.nama_wilayah = k.nama_wilayah)                         AS harga_kota,
       MAX(h.harga_rp) FILTER (WHERE h.level_wilayah = 'provinsi' AND h.nama_wilayah = k.nama_provinsi) AS harga_provinsi,
       MAX(h.harga_rp) FILTER (WHERE h.level_wilayah = 'nasional')                            AS harga_nasional
FROM mart.v_harga_lengkap h CROSS JOIN kota k
WHERE h.nama_wilayah IN (k.nama_wilayah, k.nama_provinsi) OR h.level_wilayah = 'nasional'
GROUP BY h.periode_bulan, h.nama_komoditas
ORDER BY h.nama_komoditas, h.periode_bulan;

-- BQ-07  Kelengkapan data: wilayah-komoditas dengan kelengkapan di bawah 100%
SELECT level_wilayah, nama_wilayah, nama_komoditas, periode_seharusnya, periode_terisi, kelengkapan_pct
FROM mart.v_kelengkapan
WHERE kelengkapan_pct < 100
ORDER BY kelengkapan_pct, nama_wilayah;

-- BQ-07b Ringkasan kelengkapan per level wilayah
SELECT level_wilayah,
       SUM(periode_terisi) AS sel_terisi, SUM(periode_seharusnya) AS sel_seharusnya,
       ROUND(100.0 * SUM(periode_terisi) / SUM(periode_seharusnya), 2) AS kelengkapan_pct
FROM mart.v_kelengkapan
GROUP BY level_wilayah
ORDER BY 1;

-- BQ-08  Dataset panel wilayah x komoditas x bulan untuk penelitian (unduh sebagai CSV)
SELECT periode_bulan, tahun, bulan, fase_mbg, hari_sejak_mbg,
       wilayah_key, kode_kemendagri, nama_wilayah, level_wilayah, nama_provinsi, pulau,
       komoditas_key, nama_komoditas, is_prioritas_mbg, harga_rp
FROM mart.v_harga_lengkap
ORDER BY wilayah_key, komoditas_key, periode_bulan;
