-- =====================================================================
-- DW-PANGAN-MBG : DATA PENDUKUNG (hasil scraping, API, dan regulasi)
-- Jalankan SETELAH dw_harga_pangan_pihps.sql (data utama PIHPS).
-- Isi:
--   1. dim_sumber        : 3 sumber tambahan (BGN via media, regulasi, API wilayah)
--   2. dim_wilayah       : kolom tambahan kode_kemendagri (API wilayah), zona HET beras, zona HAP gula
--   3. dim_acuan_harga   : HAP/HET dari regulasi (10 baris)
--   4. stg_sppg_provinsi : hasil scraping SPPG 38 provinsi (8 Jun 2026) + 15 provinsi (27 Mar 2026)
--   5. fact_sppg_snapshot: SPPG per provinsi (dipetakan ke 34 provinsi PIHPS) + 5 titik nasional
--   6. schema mart       : view analisis untuk menjawab pertanyaan bisnis
-- Diuji di PostgreSQL 16.
-- =====================================================================

-- 1. SUMBER TAMBAHAN ---------------------------------------------------
INSERT INTO dim_sumber VALUES (2, 'BGN', 'SPPG Operasional (laman BGN, dikutip media)', 'Badan Gizi Nasional', 'https://www.bgn.go.id/operasional-sppg', 'Scraping halaman berita/laman BGN -> CSV');
INSERT INTO dim_sumber VALUES (3, 'REGULASI', 'Harga acuan HAP/HET dari regulasi', 'Bapanas & Kemendag', NULL, 'Kurasi manual -> Excel acuan_harga.xlsx');
INSERT INTO dim_sumber VALUES (4, 'API-WIL', 'API Wilayah Indonesia (data kode wilayah Permendagri)', 'emsifa (pihak ketiga)', 'https://www.emsifa.com/api-wilayah-indonesia/api/', 'REST API JSON');

-- 2. ATRIBUT TAMBAHAN DIMENSI WILAYAH ---------------------------------
ALTER TABLE dim_wilayah ADD COLUMN kode_kemendagri VARCHAR(4);
ALTER TABLE dim_wilayah ADD COLUMN nama_resmi_api  VARCHAR(80);
ALTER TABLE dim_wilayah ADD COLUMN catatan_wilayah VARCHAR(120);
ALTER TABLE dim_wilayah ADD COLUMN zona_het_beras  SMALLINT;
ALTER TABLE dim_wilayah ADD COLUMN zona_hap_gula   SMALLINT;
-- kode kab/kota dari API wilayah (GET /regencies/{id_provinsi}.json), diambil 21 Okt 2026
UPDATE dim_wilayah SET kode_kemendagri = '1171', nama_resmi_api = 'KOTA BANDA ACEH', catatan_wilayah = NULL WHERE wilayah_key = 3;
UPDATE dim_wilayah SET kode_kemendagri = '1174', nama_resmi_api = 'KOTA LHOKSEUMAWE', catatan_wilayah = NULL WHERE wilayah_key = 4;
UPDATE dim_wilayah SET kode_kemendagri = '1107', nama_resmi_api = 'KABUPATEN ACEH BARAT', catatan_wilayah = 'Meulaboh adalah ibu kota Kab. Aceh Barat' WHERE wilayah_key = 5;
UPDATE dim_wilayah SET kode_kemendagri = '1275', nama_resmi_api = 'KOTA MEDAN', catatan_wilayah = NULL WHERE wilayah_key = 7;
UPDATE dim_wilayah SET kode_kemendagri = '1271', nama_resmi_api = 'KOTA SIBOLGA', catatan_wilayah = NULL WHERE wilayah_key = 8;
UPDATE dim_wilayah SET kode_kemendagri = '1273', nama_resmi_api = 'KOTA PEMATANG SIANTAR', catatan_wilayah = NULL WHERE wilayah_key = 9;
UPDATE dim_wilayah SET kode_kemendagri = '1277', nama_resmi_api = 'KOTA PADANGSIDIMPUAN', catatan_wilayah = NULL WHERE wilayah_key = 10;
UPDATE dim_wilayah SET kode_kemendagri = '1278', nama_resmi_api = 'KOTA GUNUNGSITOLI', catatan_wilayah = NULL WHERE wilayah_key = 11;
UPDATE dim_wilayah SET kode_kemendagri = '1371', nama_resmi_api = 'KOTA PADANG', catatan_wilayah = NULL WHERE wilayah_key = 13;
UPDATE dim_wilayah SET kode_kemendagri = '1375', nama_resmi_api = 'KOTA BUKITTINGGI', catatan_wilayah = NULL WHERE wilayah_key = 14;
UPDATE dim_wilayah SET kode_kemendagri = '1471', nama_resmi_api = 'KOTA PEKANBARU', catatan_wilayah = NULL WHERE wilayah_key = 16;
UPDATE dim_wilayah SET kode_kemendagri = '1473', nama_resmi_api = 'KOTA D U M A I', catatan_wilayah = NULL WHERE wilayah_key = 17;
UPDATE dim_wilayah SET kode_kemendagri = '1403', nama_resmi_api = 'KABUPATEN INDRAGIRI HILIR', catatan_wilayah = 'Tembilahan adalah ibu kota Kab. Indragiri Hilir' WHERE wilayah_key = 18;
UPDATE dim_wilayah SET kode_kemendagri = '2171', nama_resmi_api = 'KOTA B A T A M', catatan_wilayah = NULL WHERE wilayah_key = 20;
UPDATE dim_wilayah SET kode_kemendagri = '2172', nama_resmi_api = 'KOTA TANJUNG PINANG', catatan_wilayah = NULL WHERE wilayah_key = 21;
UPDATE dim_wilayah SET kode_kemendagri = '1571', nama_resmi_api = 'KOTA JAMBI', catatan_wilayah = NULL WHERE wilayah_key = 23;
UPDATE dim_wilayah SET kode_kemendagri = '1509', nama_resmi_api = 'KABUPATEN BUNGO', catatan_wilayah = NULL WHERE wilayah_key = 24;
UPDATE dim_wilayah SET kode_kemendagri = '1771', nama_resmi_api = 'KOTA BENGKULU', catatan_wilayah = NULL WHERE wilayah_key = 26;
UPDATE dim_wilayah SET kode_kemendagri = '1671', nama_resmi_api = 'KOTA PALEMBANG', catatan_wilayah = NULL WHERE wilayah_key = 28;
UPDATE dim_wilayah SET kode_kemendagri = '1674', nama_resmi_api = 'KOTA LUBUKLINGGAU', catatan_wilayah = NULL WHERE wilayah_key = 29;
UPDATE dim_wilayah SET kode_kemendagri = '1971', nama_resmi_api = 'KOTA PANGKAL PINANG', catatan_wilayah = NULL WHERE wilayah_key = 31;
UPDATE dim_wilayah SET kode_kemendagri = '1902', nama_resmi_api = 'KABUPATEN BELITUNG', catatan_wilayah = 'Tanjung Pandan adalah ibu kota Kab. Belitung' WHERE wilayah_key = 32;
UPDATE dim_wilayah SET kode_kemendagri = '1871', nama_resmi_api = 'KOTA BANDAR LAMPUNG', catatan_wilayah = NULL WHERE wilayah_key = 34;
UPDATE dim_wilayah SET kode_kemendagri = '1872', nama_resmi_api = 'KOTA METRO', catatan_wilayah = NULL WHERE wilayah_key = 35;
UPDATE dim_wilayah SET kode_kemendagri = '3673', nama_resmi_api = 'KOTA SERANG', catatan_wilayah = NULL WHERE wilayah_key = 37;
UPDATE dim_wilayah SET kode_kemendagri = '3672', nama_resmi_api = 'KOTA CILEGON', catatan_wilayah = NULL WHERE wilayah_key = 38;
UPDATE dim_wilayah SET kode_kemendagri = '3671', nama_resmi_api = 'KOTA TANGERANG', catatan_wilayah = NULL WHERE wilayah_key = 39;
UPDATE dim_wilayah SET kode_kemendagri = '3273', nama_resmi_api = 'KOTA BANDUNG', catatan_wilayah = NULL WHERE wilayah_key = 41;
UPDATE dim_wilayah SET kode_kemendagri = '3274', nama_resmi_api = 'KOTA CIREBON', catatan_wilayah = NULL WHERE wilayah_key = 42;
UPDATE dim_wilayah SET kode_kemendagri = '3278', nama_resmi_api = 'KOTA TASIKMALAYA', catatan_wilayah = NULL WHERE wilayah_key = 43;
UPDATE dim_wilayah SET kode_kemendagri = '3275', nama_resmi_api = 'KOTA BEKASI', catatan_wilayah = NULL WHERE wilayah_key = 44;
UPDATE dim_wilayah SET kode_kemendagri = '3271', nama_resmi_api = 'KOTA BOGOR', catatan_wilayah = NULL WHERE wilayah_key = 45;
UPDATE dim_wilayah SET kode_kemendagri = '3276', nama_resmi_api = 'KOTA DEPOK', catatan_wilayah = NULL WHERE wilayah_key = 46;
UPDATE dim_wilayah SET kode_kemendagri = '3272', nama_resmi_api = 'KOTA SUKABUMI', catatan_wilayah = NULL WHERE wilayah_key = 47;
UPDATE dim_wilayah SET kode_kemendagri = '3209', nama_resmi_api = 'KABUPATEN CIREBON', catatan_wilayah = NULL WHERE wilayah_key = 48;
UPDATE dim_wilayah SET kode_kemendagri = '3206', nama_resmi_api = 'KABUPATEN TASIKMALAYA', catatan_wilayah = NULL WHERE wilayah_key = 49;
UPDATE dim_wilayah SET kode_kemendagri = '3173', nama_resmi_api = 'KOTA JAKARTA PUSAT', catatan_wilayah = NULL WHERE wilayah_key = 51;
UPDATE dim_wilayah SET kode_kemendagri = '3374', nama_resmi_api = 'KOTA SEMARANG', catatan_wilayah = NULL WHERE wilayah_key = 53;
UPDATE dim_wilayah SET kode_kemendagri = '3372', nama_resmi_api = 'KOTA SURAKARTA', catatan_wilayah = NULL WHERE wilayah_key = 54;
UPDATE dim_wilayah SET kode_kemendagri = '3376', nama_resmi_api = 'KOTA TEGAL', catatan_wilayah = NULL WHERE wilayah_key = 55;
UPDATE dim_wilayah SET kode_kemendagri = '3302', nama_resmi_api = 'KABUPATEN BANYUMAS', catatan_wilayah = NULL WHERE wilayah_key = 56;
UPDATE dim_wilayah SET kode_kemendagri = '3301', nama_resmi_api = 'KABUPATEN CILACAP', catatan_wilayah = NULL WHERE wilayah_key = 57;
UPDATE dim_wilayah SET kode_kemendagri = '3319', nama_resmi_api = 'KABUPATEN KUDUS', catatan_wilayah = NULL WHERE wilayah_key = 58;
UPDATE dim_wilayah SET kode_kemendagri = '3311', nama_resmi_api = 'KABUPATEN SUKOHARJO', catatan_wilayah = NULL WHERE wilayah_key = 59;
UPDATE dim_wilayah SET kode_kemendagri = '3314', nama_resmi_api = 'KABUPATEN SRAGEN', catatan_wilayah = NULL WHERE wilayah_key = 60;
UPDATE dim_wilayah SET kode_kemendagri = '3313', nama_resmi_api = 'KABUPATEN KARANGANYAR', catatan_wilayah = NULL WHERE wilayah_key = 61;
UPDATE dim_wilayah SET kode_kemendagri = '3310', nama_resmi_api = 'KABUPATEN KLATEN', catatan_wilayah = NULL WHERE wilayah_key = 62;
UPDATE dim_wilayah SET kode_kemendagri = '3312', nama_resmi_api = 'KABUPATEN WONOGIRI', catatan_wilayah = NULL WHERE wilayah_key = 63;
UPDATE dim_wilayah SET kode_kemendagri = '3309', nama_resmi_api = 'KABUPATEN BOYOLALI', catatan_wilayah = NULL WHERE wilayah_key = 64;
UPDATE dim_wilayah SET kode_kemendagri = '3471', nama_resmi_api = 'KOTA YOGYAKARTA', catatan_wilayah = NULL WHERE wilayah_key = 66;
UPDATE dim_wilayah SET kode_kemendagri = '3578', nama_resmi_api = 'KOTA SURABAYA', catatan_wilayah = NULL WHERE wilayah_key = 68;
UPDATE dim_wilayah SET kode_kemendagri = '3573', nama_resmi_api = 'KOTA MALANG', catatan_wilayah = NULL WHERE wilayah_key = 69;
UPDATE dim_wilayah SET kode_kemendagri = '3571', nama_resmi_api = 'KOTA KEDIRI', catatan_wilayah = NULL WHERE wilayah_key = 70;
UPDATE dim_wilayah SET kode_kemendagri = '3509', nama_resmi_api = 'KABUPATEN JEMBER', catatan_wilayah = NULL WHERE wilayah_key = 71;
UPDATE dim_wilayah SET kode_kemendagri = '3510', nama_resmi_api = 'KABUPATEN BANYUWANGI', catatan_wilayah = NULL WHERE wilayah_key = 72;
UPDATE dim_wilayah SET kode_kemendagri = '3577', nama_resmi_api = 'KOTA MADIUN', catatan_wilayah = NULL WHERE wilayah_key = 73;
UPDATE dim_wilayah SET kode_kemendagri = '3574', nama_resmi_api = 'KOTA PROBOLINGGO', catatan_wilayah = NULL WHERE wilayah_key = 74;
UPDATE dim_wilayah SET kode_kemendagri = '3529', nama_resmi_api = 'KABUPATEN SUMENEP', catatan_wilayah = NULL WHERE wilayah_key = 75;
UPDATE dim_wilayah SET kode_kemendagri = '3572', nama_resmi_api = 'KOTA BLITAR', catatan_wilayah = NULL WHERE wilayah_key = 76;
UPDATE dim_wilayah SET kode_kemendagri = '5171', nama_resmi_api = 'KOTA DENPASAR', catatan_wilayah = NULL WHERE wilayah_key = 78;
UPDATE dim_wilayah SET kode_kemendagri = '5108', nama_resmi_api = 'KABUPATEN BULELENG', catatan_wilayah = 'Singaraja adalah ibu kota Kab. Buleleng' WHERE wilayah_key = 79;
UPDATE dim_wilayah SET kode_kemendagri = '5102', nama_resmi_api = 'KABUPATEN TABANAN', catatan_wilayah = NULL WHERE wilayah_key = 80;
UPDATE dim_wilayah SET kode_kemendagri = '5103', nama_resmi_api = 'KABUPATEN BADUNG', catatan_wilayah = NULL WHERE wilayah_key = 81;
UPDATE dim_wilayah SET kode_kemendagri = '5271', nama_resmi_api = 'KOTA MATARAM', catatan_wilayah = NULL WHERE wilayah_key = 83;
UPDATE dim_wilayah SET kode_kemendagri = '5272', nama_resmi_api = 'KOTA BIMA', catatan_wilayah = NULL WHERE wilayah_key = 84;
UPDATE dim_wilayah SET kode_kemendagri = '5203', nama_resmi_api = 'KABUPATEN LOMBOK TIMUR', catatan_wilayah = NULL WHERE wilayah_key = 85;
UPDATE dim_wilayah SET kode_kemendagri = '5204', nama_resmi_api = 'KABUPATEN SUMBAWA', catatan_wilayah = NULL WHERE wilayah_key = 86;
UPDATE dim_wilayah SET kode_kemendagri = '5371', nama_resmi_api = 'KOTA KUPANG', catatan_wilayah = NULL WHERE wilayah_key = 88;
UPDATE dim_wilayah SET kode_kemendagri = '5310', nama_resmi_api = 'KABUPATEN SIKKA', catatan_wilayah = 'Maumere adalah ibu kota Kab. Sikka' WHERE wilayah_key = 89;
UPDATE dim_wilayah SET kode_kemendagri = '5302', nama_resmi_api = 'KABUPATEN SUMBA TIMUR', catatan_wilayah = NULL WHERE wilayah_key = 90;
UPDATE dim_wilayah SET kode_kemendagri = '6171', nama_resmi_api = 'KOTA PONTIANAK', catatan_wilayah = NULL WHERE wilayah_key = 92;
UPDATE dim_wilayah SET kode_kemendagri = '6172', nama_resmi_api = 'KOTA SINGKAWANG', catatan_wilayah = NULL WHERE wilayah_key = 93;
UPDATE dim_wilayah SET kode_kemendagri = '6107', nama_resmi_api = 'KABUPATEN SINTANG', catatan_wilayah = NULL WHERE wilayah_key = 94;
UPDATE dim_wilayah SET kode_kemendagri = '6371', nama_resmi_api = 'KOTA BANJARMASIN', catatan_wilayah = NULL WHERE wilayah_key = 96;
UPDATE dim_wilayah SET kode_kemendagri = '6309', nama_resmi_api = 'KABUPATEN TABALONG', catatan_wilayah = 'Tanjung adalah ibu kota Kab. Tabalong' WHERE wilayah_key = 97;
UPDATE dim_wilayah SET kode_kemendagri = '6302', nama_resmi_api = 'KABUPATEN KOTABARU', catatan_wilayah = NULL WHERE wilayah_key = 98;
UPDATE dim_wilayah SET kode_kemendagri = '6271', nama_resmi_api = 'KOTA PALANGKA RAYA', catatan_wilayah = NULL WHERE wilayah_key = 100;
UPDATE dim_wilayah SET kode_kemendagri = '6202', nama_resmi_api = 'KABUPATEN KOTAWARINGIN TIMUR', catatan_wilayah = 'Sampit adalah ibu kota Kab. Kotawaringin Timur' WHERE wilayah_key = 101;
UPDATE dim_wilayah SET kode_kemendagri = '6472', nama_resmi_api = 'KOTA SAMARINDA', catatan_wilayah = NULL WHERE wilayah_key = 103;
UPDATE dim_wilayah SET kode_kemendagri = '6471', nama_resmi_api = 'KOTA BALIKPAPAN', catatan_wilayah = NULL WHERE wilayah_key = 104;
UPDATE dim_wilayah SET kode_kemendagri = '6474', nama_resmi_api = 'KOTA BONTANG', catatan_wilayah = NULL WHERE wilayah_key = 105;
UPDATE dim_wilayah SET kode_kemendagri = '6571', nama_resmi_api = 'KOTA TARAKAN', catatan_wilayah = NULL WHERE wilayah_key = 107;
UPDATE dim_wilayah SET kode_kemendagri = '6502', nama_resmi_api = 'KABUPATEN BULUNGAN', catatan_wilayah = NULL WHERE wilayah_key = 108;
UPDATE dim_wilayah SET kode_kemendagri = '6504', nama_resmi_api = 'KABUPATEN NUNUKAN', catatan_wilayah = NULL WHERE wilayah_key = 109;
UPDATE dim_wilayah SET kode_kemendagri = '7571', nama_resmi_api = 'KOTA GORONTALO', catatan_wilayah = NULL WHERE wilayah_key = 111;
UPDATE dim_wilayah SET kode_kemendagri = '7502', nama_resmi_api = 'KABUPATEN GORONTALO', catatan_wilayah = NULL WHERE wilayah_key = 112;
UPDATE dim_wilayah SET kode_kemendagri = '7371', nama_resmi_api = 'KOTA MAKASSAR', catatan_wilayah = NULL WHERE wilayah_key = 114;
UPDATE dim_wilayah SET kode_kemendagri = '7302', nama_resmi_api = 'KABUPATEN BULUKUMBA', catatan_wilayah = NULL WHERE wilayah_key = 115;
UPDATE dim_wilayah SET kode_kemendagri = '7373', nama_resmi_api = 'KOTA PALOPO', catatan_wilayah = NULL WHERE wilayah_key = 116;
UPDATE dim_wilayah SET kode_kemendagri = '7372', nama_resmi_api = 'KOTA PAREPARE', catatan_wilayah = NULL WHERE wilayah_key = 117;
UPDATE dim_wilayah SET kode_kemendagri = '7311', nama_resmi_api = 'KABUPATEN BONE', catatan_wilayah = 'Watampone adalah ibu kota Kab. Bone' WHERE wilayah_key = 118;
UPDATE dim_wilayah SET kode_kemendagri = '7471', nama_resmi_api = 'KOTA KENDARI', catatan_wilayah = NULL WHERE wilayah_key = 120;
UPDATE dim_wilayah SET kode_kemendagri = '7472', nama_resmi_api = 'KOTA BAUBAU', catatan_wilayah = NULL WHERE wilayah_key = 121;
UPDATE dim_wilayah SET kode_kemendagri = '7271', nama_resmi_api = 'KOTA PALU', catatan_wilayah = NULL WHERE wilayah_key = 123;
UPDATE dim_wilayah SET kode_kemendagri = '7202', nama_resmi_api = 'KABUPATEN BANGGAI', catatan_wilayah = NULL WHERE wilayah_key = 124;
UPDATE dim_wilayah SET kode_kemendagri = '7171', nama_resmi_api = 'KOTA MANADO', catatan_wilayah = NULL WHERE wilayah_key = 126;
UPDATE dim_wilayah SET kode_kemendagri = '7174', nama_resmi_api = 'KOTA KOTAMOBAGU', catatan_wilayah = NULL WHERE wilayah_key = 127;
UPDATE dim_wilayah SET kode_kemendagri = '7604', nama_resmi_api = 'KABUPATEN MAMUJU', catatan_wilayah = 'PIHPS menulis "Kota Mamuju"; secara administratif Mamuju adalah kabupaten' WHERE wilayah_key = 129;
UPDATE dim_wilayah SET kode_kemendagri = '7602', nama_resmi_api = 'KABUPATEN POLEWALI MANDAR', catatan_wilayah = NULL WHERE wilayah_key = 130;
UPDATE dim_wilayah SET kode_kemendagri = '7601', nama_resmi_api = 'KABUPATEN MAJENE', catatan_wilayah = NULL WHERE wilayah_key = 131;
UPDATE dim_wilayah SET kode_kemendagri = '8171', nama_resmi_api = 'KOTA AMBON', catatan_wilayah = NULL WHERE wilayah_key = 133;
UPDATE dim_wilayah SET kode_kemendagri = '8172', nama_resmi_api = 'KOTA TUAL', catatan_wilayah = NULL WHERE wilayah_key = 134;
UPDATE dim_wilayah SET kode_kemendagri = '8271', nama_resmi_api = 'KOTA TERNATE', catatan_wilayah = NULL WHERE wilayah_key = 136;
UPDATE dim_wilayah SET kode_kemendagri = '9471', nama_resmi_api = 'KOTA JAYAPURA', catatan_wilayah = NULL WHERE wilayah_key = 138;
UPDATE dim_wilayah SET kode_kemendagri = '9401', nama_resmi_api = 'KABUPATEN MERAUKE', catatan_wilayah = NULL WHERE wilayah_key = 139;
UPDATE dim_wilayah SET kode_kemendagri = '9412', nama_resmi_api = 'KABUPATEN MIMIKA', catatan_wilayah = NULL WHERE wilayah_key = 140;
UPDATE dim_wilayah SET kode_kemendagri = '9404', nama_resmi_api = 'KABUPATEN NABIRE', catatan_wilayah = NULL WHERE wilayah_key = 141;
UPDATE dim_wilayah SET kode_kemendagri = '9402', nama_resmi_api = 'KABUPATEN JAYAWIJAYA', catatan_wilayah = NULL WHERE wilayah_key = 142;
UPDATE dim_wilayah SET kode_kemendagri = '9105', nama_resmi_api = 'KABUPATEN MANOKWARI', catatan_wilayah = NULL WHERE wilayah_key = 144;
UPDATE dim_wilayah SET kode_kemendagri = '9171', nama_resmi_api = 'KOTA SORONG', catatan_wilayah = NULL WHERE wilayah_key = 145;
UPDATE dim_wilayah SET kode_kemendagri = kode_bps WHERE level_wilayah = 'provinsi';
UPDATE dim_wilayah SET zona_het_beras = 1 WHERE kode_provinsi IN ('31', '32', '33', '34', '35', '36', '18', '16', '51', '52', '71', '72', '73', '74', '75', '76');
UPDATE dim_wilayah SET zona_het_beras = 2 WHERE kode_provinsi IN ('11', '12', '13', '14', '15', '17', '19', '21', '53', '61', '62', '63', '64', '65');
UPDATE dim_wilayah SET zona_het_beras = 3 WHERE kode_provinsi IN ('81', '82', '91', '94');
UPDATE dim_wilayah SET zona_hap_gula = CASE WHEN kode_provinsi IN ('81','82','91','94') THEN 2 ELSE 1 END WHERE kode_provinsi IS NOT NULL;

-- 3. DIMENSI HARGA ACUAN (HAP/HET) -------------------------------------
CREATE TABLE dim_acuan_harga (
    acuan_key       INT           NOT NULL PRIMARY KEY,
    komoditas_key   INT           NOT NULL REFERENCES dim_komoditas(komoditas_key),
    item_acuan      VARCHAR(60)   NOT NULL,   -- item yang diatur regulasi
    jenis_acuan     VARCHAR(5)    NOT NULL,   -- HAP / HET
    zona            SMALLINT,                 -- NULL = berlaku nasional
    nilai_acuan_rp  DECIMAL(12,2) NOT NULL,
    satuan          VARCHAR(10)   NOT NULL,
    dasar_hukum     VARCHAR(120)  NOT NULL,
    berlaku_mulai   DATE          NOT NULL,
    berlaku_sampai  DATE,                     -- NULL = masih berlaku
    kesesuaian      VARCHAR(10)   NOT NULL,   -- langsung / pendekatan
    sumber_url      VARCHAR(250)
);
INSERT INTO dim_acuan_harga VALUES (1, 1, 'Beras medium', 'HET', 1, 13500.00, 'Rp/kg', 'Kepbadan No. 299 Tahun 2025', '2025-08-22', NULL, 'pendekatan', 'https://ekonomi.bisnis.com/read/20250826/12/1905760/tok-het-beras-medium-resmi-naik-ini-perinciannya');
INSERT INTO dim_acuan_harga VALUES (2, 1, 'Beras medium', 'HET', 2, 14000.00, 'Rp/kg', 'Kepbadan No. 299 Tahun 2025', '2025-08-22', NULL, 'pendekatan', 'https://ekonomi.bisnis.com/read/20250826/12/1905760/tok-het-beras-medium-resmi-naik-ini-perinciannya');
INSERT INTO dim_acuan_harga VALUES (3, 1, 'Beras medium', 'HET', 3, 15500.00, 'Rp/kg', 'Kepbadan No. 299 Tahun 2025', '2025-08-22', NULL, 'pendekatan', 'https://ekonomi.bisnis.com/read/20250826/12/1905760/tok-het-beras-medium-resmi-naik-ini-perinciannya');
INSERT INTO dim_acuan_harga VALUES (4, 2, 'Daging ayam ras (karkas)', 'HAP', NULL, 40000.00, 'Rp/kg', 'Perbadan No. 6 Tahun 2024', '2024-06-13', NULL, 'langsung', 'https://peraturan.go.id/files/peraturan-bapanas-no-6-tahun-2024.pdf');
INSERT INTO dim_acuan_harga VALUES (5, 3, 'Daging sapi paha belakang segar', 'HAP', NULL, 140000.00, 'Rp/kg', 'Perbadan No. 11 Tahun 2022', '2022-12-28', NULL, 'pendekatan', 'https://www.viva.co.id/bisnis/1559925-pemerintah-tetapkan-harga-acuan-pangan-di-tingkat-produsen-dan-konsumen-ini-daftarnya');
INSERT INTO dim_acuan_harga VALUES (6, 4, 'Telur ayam ras', 'HAP', NULL, 30000.00, 'Rp/kg', 'Perbadan No. 6 Tahun 2024', '2024-06-13', NULL, 'langsung', 'https://peraturan.go.id/files/peraturan-bapanas-no-6-tahun-2024.pdf');
INSERT INTO dim_acuan_harga VALUES (7, 5, 'Bawang merah (batas atas)', 'HAP', NULL, 41500.00, 'Rp/kg', 'Perbadan No. 11 Tahun 2022', '2022-12-28', NULL, 'langsung', 'https://www.viva.co.id/bisnis/1559925-pemerintah-tetapkan-harga-acuan-pangan-di-tingkat-produsen-dan-konsumen-ini-daftarnya');
INSERT INTO dim_acuan_harga VALUES (8, 7, 'Cabai merah keriting (batas atas)', 'HAP', NULL, 55000.00, 'Rp/kg', 'Perbadan No. 11 Tahun 2022', '2022-12-28', NULL, 'pendekatan', 'https://www.viva.co.id/bisnis/1559925-pemerintah-tetapkan-harga-acuan-pangan-di-tingkat-produsen-dan-konsumen-ini-daftarnya');
INSERT INTO dim_acuan_harga VALUES (9, 8, 'Cabai rawit merah (batas atas)', 'HAP', NULL, 57000.00, 'Rp/kg', 'Perbadan No. 11 Tahun 2022', '2022-12-28', NULL, 'pendekatan', 'https://www.viva.co.id/bisnis/1559925-pemerintah-tetapkan-harga-acuan-pangan-di-tingkat-produsen-dan-konsumen-ini-daftarnya');
INSERT INTO dim_acuan_harga VALUES (10, 9, 'Gula konsumsi', 'HAP', 1, 17500.00, 'Rp/kg', 'Relaksasi HAP gula (surat Kepala Bapanas 26 Jun 2024)', '2024-06-26', NULL, 'langsung', 'https://finance.detik.com/berita-ekonomi-bisnis/d-7414358/resmi-naik-ini-rincian-harga-gula-terbaru');
INSERT INTO dim_acuan_harga VALUES (11, 9, 'Gula konsumsi (Maluku & Papua)', 'HAP', 2, 18500.00, 'Rp/kg', 'Relaksasi HAP gula (surat Kepala Bapanas 26 Jun 2024)', '2024-06-26', NULL, 'langsung', 'https://finance.detik.com/berita-ekonomi-bisnis/d-7414358/resmi-naik-ini-rincian-harga-gula-terbaru');
INSERT INTO dim_acuan_harga VALUES (12, 10, 'Minyak goreng rakyat MinyaKita', 'HET', NULL, 15700.00, 'Rp/liter', 'Permendag No. 18 Tahun 2024', '2024-08-14', NULL, 'pendekatan', 'https://makassar.antaranews.com/berita/553303/kemendag-menetapkan-het-minyakita-sebesar-rp15700-per-liter');

-- 4. STAGING HASIL SCRAPING SPPG ---------------------------------------
CREATE TABLE stg_sppg_provinsi (
    tanggal_snapshot DATE        NOT NULL,
    nama_provinsi_sumber VARCHAR(60) NOT NULL,   -- nama apa adanya dari sumber
    jumlah_sppg      INT         NOT NULL,
    sumber_url       VARCHAR(250) NOT NULL
);
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Aceh', 737, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Sumatra Utara', 1592, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Sumatra Barat', 446, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Riau', 775, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Kepulauan Riau', 263, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Jambi', 234, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Sumatra Selatan', 850, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Kepulauan Bangka Belitung', 106, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Bengkulu', 175, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Lampung', 1209, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Banten', 1403, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'DKI Jakarta', 667, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Jawa Barat', 6721, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Jawa Tengah', 4590, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'DI Yogyakarta', 461, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Jawa Timur', 4340, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Bali', 277, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Nusa Tenggara Barat (NTB)', 871, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Nusa Tenggara Timur (NTT)', 339, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Kalimantan Barat', 566, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Kalimantan Tengah', 136, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Kalimantan Selatan', 312, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Kalimantan Timur', 326, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Kalimantan Utara', 67, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Sulawesi Utara', 203, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Gorontalo', 117, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Sulawesi Tengah', 239, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Sulawesi Barat', 225, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Sulawesi Selatan', 892, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Sulawesi Tenggara', 328, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Maluku', 124, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Maluku Utara', 125, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Papua', 92, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Papua Barat', 65, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Papua Selatan', 20, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Papua Tengah', 36, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Papua Pegunungan', 14, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-06-08', 'Papua Barat Daya', 48, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Jawa Barat', 5852, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Jawa Tengah', 4002, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Jawa Timur', 3681, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Sumatera Utara', 1237, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Banten', 1188, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Lampung', 1088, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Sulawesi Selatan', 774, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Nusa Tenggara Barat', 763, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Sumatera Selatan', 753, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Riau', 661, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Aceh', 652, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'DKI Jakarta', 542, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Kalimantan Barat', 475, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'DI Yogyakarta', 418, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');
INSERT INTO stg_sppg_provinsi VALUES ('2026-03-27', 'Sumatera Barat', 389, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit');

-- tabel pemetaan nama provinsi sumber -> provinsi PIHPS (38 provinsi -> 34 provinsi)
CREATE TABLE map_provinsi_sppg (
    nama_provinsi_sumber VARCHAR(60) NOT NULL PRIMARY KEY,
    wilayah_key          INT         NOT NULL REFERENCES dim_wilayah(wilayah_key)
);
INSERT INTO map_provinsi_sppg
SELECT DISTINCT s.nama_provinsi_sumber, w.wilayah_key
FROM stg_sppg_provinsi s
JOIN dim_wilayah w ON w.level_wilayah = 'provinsi'
 AND w.nama_wilayah = CASE
       WHEN s.nama_provinsi_sumber IN ('Papua Selatan','Papua Tengah','Papua Pegunungan') THEN 'Papua'
       WHEN s.nama_provinsi_sumber = 'Papua Barat Daya' THEN 'Papua Barat'
       WHEN s.nama_provinsi_sumber LIKE 'Nusa Tenggara Barat%' THEN 'Nusa Tenggara Barat'
       WHEN s.nama_provinsi_sumber LIKE 'Nusa Tenggara Timur%' THEN 'Nusa Tenggara Timur'
       ELSE REPLACE(s.nama_provinsi_sumber, 'Sumatra', 'Sumatera') END;

-- 5. FAKTA SNAPSHOT SPPG ----------------------------------------------
CREATE TABLE fact_sppg_snapshot (
    tanggal_key      INT  NOT NULL REFERENCES dim_tanggal(tanggal_key),  -- periode pengamatan PIHPS pada bulan yang sama
    wilayah_key      INT  NOT NULL REFERENCES dim_wilayah(wilayah_key),
    sumber_key       INT  NOT NULL REFERENCES dim_sumber(sumber_key),
    tanggal_snapshot DATE NOT NULL,                                     -- tanggal data menurut sumber
    jumlah_sppg      INT  NOT NULL,
    sumber_url       VARCHAR(250) NOT NULL,
    keterangan       VARCHAR(120),
    PRIMARY KEY (tanggal_key, wilayah_key, tanggal_snapshot)
);
-- provinsi: agregasi hasil pemetaan (Papua = 4 provinsi pemekaran, Papua Barat = 2)
INSERT INTO fact_sppg_snapshot
SELECT t.tanggal_key, m.wilayah_key, 2, s.tanggal_snapshot, SUM(s.jumlah_sppg), MIN(s.sumber_url),
       CASE WHEN COUNT(*) > 1 THEN 'Gabungan ' || COUNT(*) || ' provinsi pemekaran' END
FROM stg_sppg_provinsi s
JOIN map_provinsi_sppg m ON m.nama_provinsi_sumber = s.nama_provinsi_sumber
JOIN dim_tanggal t ON t.periode_bulan = TO_CHAR(s.tanggal_snapshot, 'YYYY-MM')
GROUP BY t.tanggal_key, m.wilayah_key, s.tanggal_snapshot;
-- nasional: titik-titik resmi yang dipublikasikan
INSERT INTO fact_sppg_snapshot VALUES (20250101, 1, 2, '2025-01-06', 190, 'https://www.antaranews.com/berita/4565490/indonesia-mulai-program-makan-bergizi-gratis-hari-ini', 'Hari pertama MBG (ANTARA)');
INSERT INTO fact_sppg_snapshot VALUES (20250901, 1, 2, '2025-09-09', 7477, 'https://news.ddtc.co.id/berita/nasional/1813528/bgn-baru-ada-7477-sppg-yang-sudah-operasional-hingga-awal-september', 'Pernyataan Kepala BGN (DDTCNews)');
INSERT INTO fact_sppg_snapshot VALUES (20260101, 1, 2, '2026-01-20', 21102, 'https://www.bgn.go.id/news/siaran-pers/awal-2026-program-mbg-jangkau-hampir-60-juta-penerima-manfaat', 'Siaran pers BGN SIPERS-26/BGN/01/2026');
INSERT INTO fact_sppg_snapshot VALUES (20260302, 1, 2, '2026-03-27', 25491, 'https://periskop.id/artikel/20260327/data-sppg-indonesia-2026-jawa-barat-terbanyak-dari-25491-unit', 'Data laman BGN diolah Periskop.id');
INSERT INTO fact_sppg_snapshot VALUES (20260601, 1, 2, '2026-06-08', 29991, 'https://www.idntimes.com/news/indonesia/data-sebaran-sppg-di-indonesia-per-juni-2026-jawa-barat-terbanyak-00-fcqw5-7lsnkw', 'Data laman BGN diolah IDN Times');

-- 6. VIEW MART (menjawab pertanyaan bisnis) ---------------------------
CREATE SCHEMA IF NOT EXISTS mart;

-- 6.1 tabel lebar siap dashboard
CREATE OR REPLACE VIEW mart.v_harga_lengkap AS
SELECT t.tanggal, t.periode_bulan, t.tahun, t.bulan, t.fase_mbg, t.hari_sejak_mbg,
       w.wilayah_key, w.nama_wilayah, w.level_wilayah, w.nama_provinsi, w.pulau, w.kode_kemendagri,
       k.komoditas_key, k.nama_komoditas, k.kategori, k.is_prioritas_mbg, k.satuan_standar,
       f.harga_rp
FROM fact_harga_pangan f
JOIN dim_tanggal t   ON t.tanggal_key = f.tanggal_key
JOIN dim_wilayah w   ON w.wilayah_key = f.wilayah_key
JOIN dim_komoditas k ON k.komoditas_key = f.komoditas_key;

-- 6.2 perubahan tahunan (yoy) pada bulan yang sama -> menghindari efek musim
CREATE OR REPLACE VIEW mart.v_harga_yoy AS
SELECT c.periode_bulan, c.wilayah_key, c.nama_wilayah, c.level_wilayah, c.nama_provinsi,
       c.komoditas_key, c.nama_komoditas, c.fase_mbg, c.harga_rp, p.harga_rp AS harga_tahun_lalu,
       ROUND(100.0 * (c.harga_rp - p.harga_rp) / p.harga_rp, 2) AS perubahan_yoy_pct
FROM mart.v_harga_lengkap c
JOIN mart.v_harga_lengkap p
  ON p.wilayah_key = c.wilayah_key AND p.komoditas_key = c.komoditas_key
 AND p.tahun = c.tahun - 1 AND p.bulan = c.bulan;

-- 6.3 rata-rata, volatilitas (koefisien variasi) per fase MBG
CREATE OR REPLACE VIEW mart.v_ringkasan_fase AS
SELECT wilayah_key, nama_wilayah, level_wilayah, komoditas_key, nama_komoditas, fase_mbg,
       COUNT(*) AS jumlah_periode, ROUND(AVG(harga_rp), 0) AS harga_rata2,
       MIN(harga_rp) AS harga_min, MAX(harga_rp) AS harga_maks,
       ROUND(100 * STDDEV_SAMP(harga_rp) / AVG(harga_rp), 2) AS koef_variasi_pct
FROM mart.v_harga_lengkap
GROUP BY wilayah_key, nama_wilayah, level_wilayah, komoditas_key, nama_komoditas, fase_mbg;

-- 6.4 status terhadap harga acuan (hanya periode setelah acuan berlaku)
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

-- 6.5 disparitas antarprovinsi per komoditas per periode
CREATE OR REPLACE VIEW mart.v_disparitas_provinsi AS
SELECT periode_bulan, komoditas_key, nama_komoditas, COUNT(*) AS jumlah_provinsi,
       MIN(harga_rp) AS harga_terendah, MAX(harga_rp) AS harga_tertinggi,
       ROUND(AVG(harga_rp), 0) AS harga_rata2,
       ROUND(100 * STDDEV_SAMP(harga_rp) / AVG(harga_rp), 2) AS koef_variasi_antarprov_pct
FROM mart.v_harga_lengkap
WHERE level_wilayah = 'provinsi'
GROUP BY periode_bulan, komoditas_key, nama_komoditas;

-- 6.6 keterkaitan jumlah SPPG (Juni 2026) dengan perubahan harga yoy Juni 2026 per provinsi
CREATE OR REPLACE VIEW mart.v_harga_vs_sppg_provinsi AS
SELECT y.wilayah_key, y.nama_wilayah AS provinsi, s.jumlah_sppg,
       NTILE(4) OVER (PARTITION BY y.komoditas_key ORDER BY s.jumlah_sppg) AS kuartil_sppg,
       y.komoditas_key, y.nama_komoditas, y.harga_rp, y.harga_tahun_lalu, y.perubahan_yoy_pct
FROM mart.v_harga_yoy y
JOIN fact_sppg_snapshot s
  ON s.wilayah_key = y.wilayah_key AND s.tanggal_snapshot = DATE '2026-06-08'
WHERE y.level_wilayah = 'provinsi' AND y.periode_bulan = '2026-06';

-- 6.7 kelengkapan data per wilayah dan komoditas
CREATE OR REPLACE VIEW mart.v_kelengkapan AS
SELECT w.wilayah_key, w.nama_wilayah, w.level_wilayah, k.komoditas_key, k.nama_komoditas,
       (SELECT COUNT(*) FROM dim_tanggal) AS periode_seharusnya,
       COUNT(f.harga_rp) AS periode_terisi,
       ROUND(100.0 * COUNT(f.harga_rp) / (SELECT COUNT(*) FROM dim_tanggal), 1) AS kelengkapan_pct
FROM dim_wilayah w CROSS JOIN dim_komoditas k
LEFT JOIN fact_harga_pangan f ON f.wilayah_key = w.wilayah_key AND f.komoditas_key = k.komoditas_key
GROUP BY w.wilayah_key, w.nama_wilayah, w.level_wilayah, k.komoditas_key, k.nama_komoditas;

