"""Membaca file Excel ekspor PIHPS (format lebar) dan mengubahnya menjadi baris panjang (aturan T-01 s.d. T-05).

Format yang didukung (dideteksi otomatis):
  - Ada satu baris judul kolom yang berisi minimal 3 tanggal (kolom tanggal pengamatan).
  - Di sebelah kiri kolom tanggal ada kolom nama wilayah (boleh didahului kolom "No").
  - Setiap baris di bawahnya = satu wilayah (Nasional, provinsi, atau kab/kota).
  - Nilai harga bisa berupa angka, teks "14,550", atau "-" (tidak ada data).
"""
from openpyxl import load_workbook

from .parsing import parse_tanggal, norm_nama

MAX_HEADER_SCAN = 40


class FormatExcelTidakDikenal(Exception):
    pass


def baca_excel_pihps(path):
    """Mengembalikan dict: sheet, baris_header, kolom_nama, tanggal (list date), judul (teks di atas header),
    baris (list of (nomor_baris_excel, nama_wilayah, [nilai per tanggal]))."""
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        for ws in wb.worksheets:
            rows = list(ws.iter_rows(values_only=True))
            info = _deteksi(rows)
            if info:
                info["sheet"] = ws.title
                return info
    finally:
        wb.close()
    raise FormatExcelTidakDikenal(
        "Tidak ditemukan baris judul berisi tanggal di %s. Jalankan: python -m etl.run inspect <file>" % path)


def _deteksi(rows):
    header_idx, date_cols = None, []
    for i, r in enumerate(rows[:MAX_HEADER_SCAN]):
        cols = [(j, parse_tanggal(v)) for j, v in enumerate(r or ())]
        cols = [(j, d) for j, d in cols if d is not None]
        if len(cols) >= 3:
            header_idx, date_cols = i, cols
            break
    if header_idx is None:
        return None
    first_date_col = min(j for j, _ in date_cols)
    data = rows[header_idx + 1:]
    # kolom nama = kolom di kiri tanggal yang paling banyak berisi teks (bukan angka)
    skor = {}
    for r in data[:200]:
        for j in range(first_date_col):
            v = r[j] if r and j < len(r) else None
            if isinstance(v, str) and v.strip() and not v.strip().replace(".", "").isdigit():
                skor[j] = skor.get(j, 0) + 1
    if not skor:
        raise FormatExcelTidakDikenal("Kolom nama wilayah tidak ditemukan di kiri kolom tanggal.")
    name_col = max(skor, key=lambda j: (skor[j], j))
    judul = " ".join(str(v) for r in rows[:header_idx] for v in (r or ()) if isinstance(v, str))
    baris = []
    for k, r in enumerate(data):
        if not r or name_col >= len(r):
            continue
        nama = r[name_col]
        if not isinstance(nama, str) or not nama.strip():
            continue
        nilai = [(d, r[j] if j < len(r) else None) for j, d in date_cols]
        baris.append((header_idx + 2 + k, nama.strip(), nilai))
    return {"baris_header": header_idx + 1, "kolom_nama": name_col + 1, "tanggal": [d for _, d in date_cols],
            "judul": judul, "baris": baris}


def tebak_komoditas(nama_file, judul, komoditas):
    """komoditas: list dict {komoditas_key, nama_komoditas, kata_kunci_file}.
    Mencocokkan kata kunci terpanjang di nama file, lalu di judul tabel (aturan T-02)."""
    for teks in (nama_file, judul):
        t = " " + norm_nama(str(teks).replace("_", " ").replace("-", " ").replace(".", " ")) + " "
        cocok = []
        for k in komoditas:
            for kw in str(k["kata_kunci_file"]).split("|"):
                kw = kw.strip().upper()
                if kw and (" " + kw + " ") in t:
                    cocok.append((len(kw), k["komoditas_key"]))
        if cocok:
            return max(cocok)[1]
    return None


def peta_wilayah(dim_wilayah, alias_pihps):
    """nama ternormalisasi -> wilayah_key (dari dim_wilayah + sheet alias_pihps)."""
    peta = {norm_nama(n): k for k, n in dim_wilayah}
    for nama, k in alias_pihps:
        peta[norm_nama(nama)] = k
    return peta
