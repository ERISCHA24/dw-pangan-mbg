"""Job ETL per sumber: extract -> transform -> load. Dipanggil dari etl/run.py dan DAG Airflow."""
import csv
import datetime as dt
import json

from openpyxl import load_workbook

from . import config, db
from .logger import EtlLogger, new_batch_id
from .extract.sumber import PihpsExcelExtractor, SppgCsvExtractor, ExcelReferenceExtractor, WilayahApiExtractor
from .transform.parsing import parse_angka, kunci_wilayah_api, norm_nama
from .transform.pihps import baca_excel_pihps, tebak_komoditas, peta_wilayah, FormatExcelTidakDikenal
from .transform.tanggal import atribut_tanggal


def log(msg):
    print("[%s] %s" % (dt.datetime.now().strftime("%H:%M:%S"), msg), flush=True)


# =====================================================================
# 0. Membuat schema, tabel, view
# =====================================================================
def job_init_db():
    with db.connect() as conn:
        for f in ["00_schemas.sql", "01_dw_tables.sql", "02_meta_stg_tables.sql"]:
            db.run_sql_file(conn, config.SQL_DIR / f)
            log("OK  %s" % f)


def job_mart():
    with db.connect() as conn:
        for f in ["03_mart_views.sql", "04_grants.sql"]:
            db.run_sql_file(conn, config.SQL_DIR / f)
            log("OK  %s" % f)


# =====================================================================
# Membaca sheet Excel referensi menjadi list of dict
# =====================================================================
def baca_sheet(nama_file, sheet):
    wb = load_workbook(config.REFERENSI / nama_file, read_only=True, data_only=True)
    try:
        rows = list(wb[sheet].iter_rows(values_only=True))
    finally:
        wb.close()
    header = [str(h).strip() for h in rows[0]]
    return [dict(zip(header, r)) for r in rows[1:] if any(v is not None for v in r)]


def _tgl(v):
    if v is None or v == "":
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    return dt.date.fromisoformat(str(v)[:10])


# =====================================================================
# 1. Referensi internal -> dim_komoditas, dim_level_harga, dim_sumber, dim_wilayah, dim_acuan_harga
# =====================================================================
def job_referensi(force=False):
    batch = new_batch_id("REFERENSI")
    with db.connect() as conn:
        lg = EtlLogger(conn, batch, "REFERENSI")
        hasil = ExcelReferenceExtractor(batch, config.REFERENSI, lg, force).run()
        baru = [h for h in hasil if h.status == "SUCCESS"]
        if not baru:
            log("Referensi tidak berubah (checksum sama). Lewati. Pakai --force untuk memaksa.")
            return
        log_ids = {h.objek: lg.start(h.objek, h.raw_path, h.checksum) for h in baru}

        kom = baca_sheet("referensi_umum.xlsx", "komoditas")
        for k in kom:
            db.execute(conn, """
                INSERT INTO dim_komoditas VALUES (%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (komoditas_key) DO UPDATE SET kode_komoditas=EXCLUDED.kode_komoditas,
                  nama_komoditas=EXCLUDED.nama_komoditas, kategori=EXCLUDED.kategori,
                  kelompok_menu_mbg=EXCLUDED.kelompok_menu_mbg, satuan_standar=EXCLUDED.satuan_standar,
                  is_prioritas_mbg=EXCLUDED.is_prioritas_mbg""",
                (k["komoditas_key"], k["kode_komoditas"], k["nama_komoditas"], k["kategori"],
                 k["kelompok_menu_mbg"], k["satuan_standar"], bool(k["is_prioritas_mbg"])))
        for r in baca_sheet("referensi_umum.xlsx", "level_harga"):
            db.execute(conn, """INSERT INTO dim_level_harga VALUES (%s,%s,%s) ON CONFLICT (level_harga_key)
                DO UPDATE SET kode_level=EXCLUDED.kode_level, nama_level=EXCLUDED.nama_level""",
                (r["level_harga_key"], r["kode_level"], r["nama_level"]))
        for r in baca_sheet("referensi_umum.xlsx", "sumber"):
            db.execute(conn, """INSERT INTO dim_sumber VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (sumber_key)
                DO UPDATE SET kode_sumber=EXCLUDED.kode_sumber, nama_sumber=EXCLUDED.nama_sumber,
                  instansi=EXCLUDED.instansi, url=EXCLUDED.url, metode_akses=EXCLUDED.metode_akses""",
                (r["sumber_key"], r["kode_sumber"], r["nama_sumber"], r["instansi"], r["url"], r["metode_akses"]))

        zona = {str(z["kode_provinsi"]): z for z in baca_sheet("map_wilayah.xlsx", "zona_provinsi")}
        wil = baca_sheet("map_wilayah.xlsx", "wilayah")
        for w in wil:
            kp = None if w["kode_provinsi"] is None else str(w["kode_provinsi"])
            z = zona.get(kp, {})
            db.execute(conn, """
                INSERT INTO dim_wilayah (wilayah_key, kode_bps, nama_wilayah, level_wilayah, tipe_kab_kota,
                  kode_provinsi, nama_provinsi, pulau, catatan_wilayah, zona_het_beras, zona_hap_gula)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (wilayah_key) DO UPDATE SET kode_bps=EXCLUDED.kode_bps, nama_wilayah=EXCLUDED.nama_wilayah,
                  level_wilayah=EXCLUDED.level_wilayah, tipe_kab_kota=EXCLUDED.tipe_kab_kota,
                  kode_provinsi=EXCLUDED.kode_provinsi, nama_provinsi=EXCLUDED.nama_provinsi, pulau=EXCLUDED.pulau,
                  catatan_wilayah=EXCLUDED.catatan_wilayah, zona_het_beras=EXCLUDED.zona_het_beras,
                  zona_hap_gula=EXCLUDED.zona_hap_gula""",
                (w["wilayah_key"], None if w["kode_bps"] is None else str(w["kode_bps"]), w["nama_wilayah"],
                 w["level_wilayah"], w["tipe_kab_kota"], kp, w["nama_provinsi"], w["pulau"], w["catatan_wilayah"],
                 z.get("zona_het_beras"), z.get("zona_hap_gula")))
        # provinsi: kode_kemendagri = kode_bps (2 digit)
        db.execute(conn, "UPDATE dim_wilayah SET kode_kemendagri = kode_bps WHERE level_wilayah = 'provinsi'")

        kode_ke_key = {k["kode_komoditas"]: k["komoditas_key"] for k in kom}
        acuan = baca_sheet("acuan_harga.xlsx", "acuan")
        for a in acuan:
            db.execute(conn, """
                INSERT INTO dim_acuan_harga VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (acuan_key) DO UPDATE SET komoditas_key=EXCLUDED.komoditas_key, item_acuan=EXCLUDED.item_acuan,
                  jenis_acuan=EXCLUDED.jenis_acuan, zona=EXCLUDED.zona, nilai_acuan_rp=EXCLUDED.nilai_acuan_rp,
                  satuan=EXCLUDED.satuan, dasar_hukum=EXCLUDED.dasar_hukum, berlaku_mulai=EXCLUDED.berlaku_mulai,
                  berlaku_sampai=EXCLUDED.berlaku_sampai, kesesuaian=EXCLUDED.kesesuaian, sumber_url=EXCLUDED.sumber_url""",
                (a["acuan_key"], kode_ke_key[a["kode_komoditas"]], a["item_acuan"], a["jenis_acuan"], a["zona"],
                 a["nilai_acuan_rp"], a["satuan"], a["dasar_hukum"], _tgl(a["berlaku_mulai"]), _tgl(a["berlaku_sampai"]),
                 a["kesesuaian"], a["sumber_url"]))
        jumlah = {"referensi_umum.xlsx": len(kom), "map_wilayah.xlsx": len(wil), "acuan_harga.xlsx": len(acuan)}
        for objek, lid in log_ids.items():
            lg.finish(lid, "SUCCESS", jumlah.get(objek, 0), 0)
        log("Referensi dimuat: %d komoditas, %d wilayah, %d acuan harga" % (len(kom), len(wil), len(acuan)))


# =====================================================================
# 2. API wilayah -> kode_kemendagri & nama_resmi_api kab/kota
# =====================================================================
def job_wilayah_api(offline=False):
    batch = new_batch_id("API-WIL")
    with db.connect() as conn:
        lg = EtlLogger(conn, batch, "API-WIL")
        prov = [r[0] for r in db.fetchall(conn, "SELECT kode_bps FROM dim_wilayah WHERE level_wilayah='provinsi' ORDER BY kode_bps")]
        hasil = WilayahApiExtractor(batch, prov, offline, lg).run()
        db.execute(conn, "TRUNCATE stg.wilayah_api")
        stg = []
        for h in hasil:
            lid = lg.start(h.objek, h.raw_path, h.checksum)
            if h.status != "SUCCESS":
                lg.finish(lid, "FAILED", 0, 0, h.pesan)
                log("GAGAL %s: %s" % (h.objek, h.pesan))
                continue
            stg += [(batch, d["id"], d["province_id"], d["name"]) for d in h.payload]
            lg.finish(lid, "SUCCESS", len(h.payload), 0, h.pesan or None)
        db.copy_rows(conn, "stg.wilayah_api", ["batch_id", "id_wilayah", "province_id", "nama"], stg)

        api = {}
        for _, kid, pid, nama in stg:
            tipe, inti = kunci_wilayah_api(nama)
            api[(pid, tipe, inti)] = (kid, nama)
        alias = {w["wilayah_key"]: w["alias_api"] for w in baca_sheet("map_wilayah.xlsx", "wilayah") if w["alias_api"]}
        kab = db.fetchall(conn, "SELECT wilayah_key, nama_wilayah, tipe_kab_kota, kode_provinsi FROM dim_wilayah WHERE level_wilayah='kab_kota'")
        cocok, rejects = 0, []
        for wk, nama, tipe_pihps, kp in kab:
            tipe, inti = kunci_wilayah_api(alias.get(wk) or nama)
            tipe = tipe or ("KABUPATEN" if tipe_pihps == "Kabupaten" else "KOTA")
            hit = api.get((kp, tipe, inti))
            if hit:
                db.execute(conn, "UPDATE dim_wilayah SET kode_kemendagri=%s, nama_resmi_api=%s WHERE wilayah_key=%s",
                           (hit[0], hit[1], wk))
                cocok += 1
            else:
                rejects.append(("dim_wilayah", "nama tidak ditemukan di API (isi alias_api di map_wilayah.xlsx)",
                                "%s | %s" % (wk, nama)))
        lg.reject(rejects)
        log("API wilayah: %d dari %d kab/kota mendapat kode; %d belum cocok" % (cocok, len(kab), len(rejects)))


# =====================================================================
# 3. PIHPS: file Excel -> stg.pihps_harga -> dim_tanggal + fact_harga_pangan
# =====================================================================
def job_pihps(force=False):
    batch = new_batch_id("PIHPS")
    with db.connect() as conn:
        lg = EtlLogger(conn, batch, "PIHPS")
        hasil = PihpsExcelExtractor(batch, config.INBOX_PIHPS, lg, force).run()
        if not hasil:
            log("Tidak ada file .xlsx di %s" % config.INBOX_PIHPS)
            return
        komoditas = [{"komoditas_key": r[0], "nama_komoditas": r[1], "kata_kunci_file": r[2]} for r in
                     db.fetchall(conn, "SELECT komoditas_key, nama_komoditas, kode_komoditas FROM dim_komoditas")]
        kw = {k["kode_komoditas"]: k["kata_kunci_file"] for k in baca_sheet("referensi_umum.xlsx", "komoditas")}
        kode = dict(db.fetchall(conn, "SELECT komoditas_key, kode_komoditas FROM dim_komoditas"))
        for k in komoditas:
            k["kata_kunci_file"] = kw.get(kode[k["komoditas_key"]], k["nama_komoditas"])
        alias = [(a["nama_di_file"], a["wilayah_key"]) for a in baca_sheet("map_wilayah.xlsx", "alias_pihps")]
        peta = peta_wilayah(db.fetchall(conn, "SELECT wilayah_key, nama_wilayah FROM dim_wilayah"), alias)

        db.execute(conn, "TRUNCATE stg.pihps_harga")
        semua_tanggal, total = set(), 0
        for h in hasil:
            if h.status == "SKIPPED":
                log("LEWATI %s (sudah pernah dimuat)" % h.objek)
                continue
            lid = lg.start(h.objek, h.raw_path, h.checksum)
            try:
                info = baca_excel_pihps(h.payload)
            except FormatExcelTidakDikenal as e:
                lg.finish(lid, "FAILED", 0, 0, str(e)); log("GAGAL %s: %s" % (h.objek, e)); continue
            kkey = tebak_komoditas(h.objek, info["judul"], komoditas)
            if kkey is None:
                msg = "komoditas tidak dikenali dari nama file/judul; ganti nama file, mis. pihps_beras.xlsx"
                lg.finish(lid, "FAILED", 0, 0, msg); log("GAGAL %s: %s" % (h.objek, msg)); continue
            rows, rejects = [], []
            for nomor, nama, nilai in info["baris"]:
                wk = peta.get(norm_nama(nama))
                if wk is None:
                    rejects.append((h.objek, "nama wilayah tidak dikenal", "baris %d: %s" % (nomor, nama)))
                    continue
                for tgl, v in nilai:
                    harga, alasan = parse_angka(v)
                    if harga is None:
                        rejects.append((h.objek, alasan, "baris %d %s %s: %r" % (nomor, nama, tgl, v)))
                        continue
                    rows.append((batch, h.objek, kkey, wk, tgl, None if v is None else str(v), harga))
                    semua_tanggal.add(tgl)
            db.copy_rows(conn, "stg.pihps_harga",
                         ["batch_id", "nama_file", "komoditas_key", "wilayah_key", "tanggal", "harga_teks", "harga_rp"], rows)
            lg.reject(rejects)
            lg.finish(lid, "SUCCESS", len(rows), len(rejects),
                      "sheet %s, header baris %d, %d tanggal" % (info["sheet"], info["baris_header"], len(info["tanggal"])))
            total += len(rows)
            log("OK  %-35s komoditas_key=%s  %5d harga  %4d ditolak" % (h.objek, kkey, len(rows), len(rejects)))

        # dim_tanggal: tambahkan tanggal pengamatan baru
        for t in sorted(semua_tanggal):
            db.execute(conn, """INSERT INTO dim_tanggal VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (tanggal_key) DO UPDATE SET fase_mbg=EXCLUDED.fase_mbg, hari_sejak_mbg=EXCLUDED.hari_sejak_mbg""",
                atribut_tanggal(t))
        # fakta: upsert dari staging (aturan T-12)
        db.execute(conn, """
            INSERT INTO fact_harga_pangan (tanggal_key, wilayah_key, komoditas_key, level_harga_key, sumber_key, harga_rp)
            SELECT DISTINCT ON (s.tanggal, s.wilayah_key, s.komoditas_key)
                   TO_CHAR(s.tanggal, 'YYYYMMDD')::INT, s.wilayah_key, s.komoditas_key, %s, %s, s.harga_rp
            FROM stg.pihps_harga s
            ORDER BY s.tanggal, s.wilayah_key, s.komoditas_key, s.nama_file DESC
            ON CONFLICT (tanggal_key, wilayah_key, komoditas_key, level_harga_key, sumber_key)
            DO UPDATE SET harga_rp = EXCLUDED.harga_rp""", (config.LEVEL_HARGA_KEY, config.SUMBER_PIHPS))
        n = db.fetchone(conn, "SELECT COUNT(*) FROM fact_harga_pangan")[0]
        log("PIHPS selesai: %d baris diproses, %d tanggal; fact_harga_pangan sekarang %d baris" % (total, len(semua_tanggal), n))


# =====================================================================
# 4. SPPG: CSV -> stg_sppg_provinsi -> map_provinsi_sppg -> fact_sppg_snapshot
# =====================================================================
ATURAN_PETA_PROVINSI = """
INSERT INTO map_provinsi_sppg (nama_provinsi_sumber, wilayah_key)
SELECT DISTINCT s.nama_provinsi_sumber, w.wilayah_key
FROM stg_sppg_provinsi s
JOIN dim_wilayah w ON w.level_wilayah = 'provinsi'
 AND w.nama_wilayah = CASE
       WHEN s.nama_provinsi_sumber IN ('Papua Selatan','Papua Tengah','Papua Pegunungan') THEN 'Papua'
       WHEN s.nama_provinsi_sumber = 'Papua Barat Daya' THEN 'Papua Barat'
       WHEN s.nama_provinsi_sumber LIKE 'Nusa Tenggara Barat%%' THEN 'Nusa Tenggara Barat'
       WHEN s.nama_provinsi_sumber LIKE 'Nusa Tenggara Timur%%' THEN 'Nusa Tenggara Timur'
       ELSE REPLACE(s.nama_provinsi_sumber, 'Sumatra', 'Sumatera') END
ON CONFLICT (nama_provinsi_sumber) DO NOTHING"""

FAKTA_SPPG_PROVINSI = """
INSERT INTO fact_sppg_snapshot
SELECT t.tanggal_key, m.wilayah_key, %s, s.tanggal_snapshot, SUM(s.jumlah_sppg), MIN(s.sumber_url),
       CASE WHEN COUNT(*) > 1 THEN 'Gabungan ' || COUNT(*) || ' provinsi pemekaran' END
FROM stg_sppg_provinsi s
JOIN map_provinsi_sppg m ON m.nama_provinsi_sumber = s.nama_provinsi_sumber
JOIN dim_tanggal t ON t.periode_bulan = TO_CHAR(s.tanggal_snapshot, 'YYYY-MM')
WHERE s.tanggal_snapshot = %s
GROUP BY t.tanggal_key, m.wilayah_key, s.tanggal_snapshot"""


def job_sppg(force=False):
    batch = new_batch_id("BGN")
    with db.connect() as conn:
        lg = EtlLogger(conn, batch, "BGN")
        hasil = SppgCsvExtractor(batch, config.INBOX_SPPG, lg, force).run()
        tgl_prov, nasional = set(), []
        for h in hasil:
            if h.status == "SKIPPED":
                log("LEWATI %s (sudah pernah dimuat)" % h.objek)
                continue
            lid = lg.start(h.objek, h.raw_path, h.checksum)
            with open(h.payload, newline="", encoding="utf-8-sig") as f:
                data = list(csv.DictReader(f))
            if data and "nama_provinsi_sumber" in data[0]:
                tgl = {r["tanggal_snapshot"] for r in data}
                for t in tgl:
                    db.execute(conn, "DELETE FROM stg_sppg_provinsi WHERE tanggal_snapshot = %s", (t,))
                db.copy_rows(conn, "stg_sppg_provinsi", ["tanggal_snapshot", "nama_provinsi_sumber", "jumlah_sppg", "sumber_url"],
                             [(r["tanggal_snapshot"], r["nama_provinsi_sumber"].strip(), int(r["jumlah_sppg"]), r["sumber_url"]) for r in data])
                tgl_prov |= tgl
            else:
                nasional += data
            lg.finish(lid, "SUCCESS", len(data), 0)
            log("OK  %-35s %d baris" % (h.objek, len(data)))

        db.execute(conn, ATURAN_PETA_PROVINSI)
        belum = db.fetchall(conn, """SELECT DISTINCT nama_provinsi_sumber FROM stg_sppg_provinsi
                                     WHERE nama_provinsi_sumber NOT IN (SELECT nama_provinsi_sumber FROM map_provinsi_sppg)""")
        lg.reject([("map_provinsi_sppg", "nama provinsi belum dipetakan", r[0]) for r in belum])
        for t in sorted(tgl_prov):
            db.execute(conn, """DELETE FROM fact_sppg_snapshot WHERE tanggal_snapshot = %s
                                AND wilayah_key IN (SELECT wilayah_key FROM dim_wilayah WHERE level_wilayah='provinsi')""", (t,))
            db.execute(conn, FAKTA_SPPG_PROVINSI, (config.SUMBER_BGN, t))
        rejects = []
        for r in nasional:
            tk = db.fetchone(conn, "SELECT tanggal_key FROM dim_tanggal WHERE periode_bulan = %s", (r["tanggal_snapshot"][:7],))
            if not tk:
                rejects.append(("sppg_nasional", "periode belum ada di dim_tanggal (muat PIHPS bulan itu dulu)", str(r)))
                continue
            db.execute(conn, """INSERT INTO fact_sppg_snapshot VALUES (%s, 1, %s, %s, %s, %s, %s)
                ON CONFLICT (tanggal_key, wilayah_key, tanggal_snapshot) DO UPDATE SET jumlah_sppg=EXCLUDED.jumlah_sppg,
                  sumber_url=EXCLUDED.sumber_url, keterangan=EXCLUDED.keterangan""",
                (tk[0], config.SUMBER_BGN, r["tanggal_snapshot"], int(r["jumlah_sppg"]), r["sumber_url"], r.get("keterangan") or None))
        lg.reject(rejects)
        n = db.fetchone(conn, "SELECT COUNT(*) FROM fact_sppg_snapshot")[0]
        log("SPPG selesai: %d snapshot provinsi, %d titik nasional; fact_sppg_snapshot %d baris; %d nama belum dipetakan"
            % (len(tgl_prov), len(nasional) - len(rejects), n, len(belum)))


# ---------------------------------------------------------------------------
# Snapshot view mart untuk dashboard Streamlit
# ---------------------------------------------------------------------------
def job_snapshot():
    """Mengekspor setiap view mart ke dashboard/snapshot/<view>.csv.gz + _info.json.
    Dashboard membaca file ini bila tidak bisa terhubung ke database (mis. di Streamlit Community Cloud)."""
    import gzip
    import io
    import json
    import datetime as dt

    config.SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    info = {"dibuat": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "view": {}}
    with db.connect() as conn:
        for v in config.VIEW_DASHBOARD:
            buf = io.StringIO()
            db.copy_out(conn, "SELECT * FROM mart.%s" % v, buf)
            teks = buf.getvalue()
            tujuan = config.SNAPSHOT_DIR / ("%s.csv.gz" % v)
            # mtime=0 agar file tidak berubah bila isinya sama (rapi untuk Git)
            with open(tujuan, "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as gz:
                gz.write(teks.encode("utf-8"))
            baris = max(teks.count("\n") - 1, 0)
            info["view"][v] = baris
            log("OK  snapshot %-28s %6d baris -> %s" % (v, baris, tujuan.name))
        info["tanggal_data_terbaru"] = str(db.fetchone(conn, "SELECT MAX(tanggal) FROM mart.v_harga_lengkap")[0])
    with open(config.SNAPSHOT_DIR / "_info.json", "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    log("Snapshot selesai: %d view, data terbaru %s" % (len(info["view"]), info["tanggal_data_terbaru"]))
