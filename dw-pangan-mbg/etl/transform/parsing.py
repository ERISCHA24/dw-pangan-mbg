"""Fungsi kecil untuk membersihkan angka, tanggal, dan nama wilayah (aturan T-03, T-05, T-08)."""
import datetime as dt
import re

BULAN = {
    "jan": 1, "januari": 1, "january": 1, "feb": 2, "februari": 2, "february": 2, "mar": 3, "maret": 3, "march": 3,
    "apr": 4, "april": 4, "mei": 5, "may": 5, "jun": 6, "juni": 6, "june": 6, "jul": 7, "juli": 7, "july": 7,
    "agu": 8, "agt": 8, "agus": 8, "agustus": 8, "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
    "okt": 10, "oktober": 10, "oct": 10, "october": 10, "nov": 11, "nopember": 11, "november": 11,
    "des": 12, "desember": 12, "dec": 12, "december": 12,
}
KOSONG = {"", "-", "–", "—", "n/a", "na", "null", "none"}


def parse_tanggal(v):
    """Mengubah isi sel header menjadi date. Mengembalikan None jika bukan tanggal.

    Bentuk yang dikenali: objek datetime/date dari Excel, '01/10/2026', '01/ 10/ 2026',
    '01-10-2026', '2026-10-01', '1 Okt 2026', '01 Oktober 2026'.
    """
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    if not isinstance(v, str):
        return None
    s = re.sub(r"\s+", "", v.strip())
    m = re.fullmatch(r"(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})", s)
    if m:
        d, mo, y = map(int, m.groups())
        return _date(y, mo, d)
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        y, mo, d = map(int, m.groups())
        return _date(y, mo, d)
    m = re.fullmatch(r"(\d{1,2})\s*([A-Za-z]+)\.?\s*(\d{4})", v.strip())
    if m and m.group(2).lower() in BULAN:
        return _date(int(m.group(3)), BULAN[m.group(2).lower()], int(m.group(1)))
    return None


def _date(y, mo, d):
    try:
        return dt.date(y, mo, d)
    except ValueError:
        return None


def parse_angka(v):
    """Mengubah isi sel harga menjadi float.

    Hasil: (nilai, alasan_tolak). nilai None berarti sel tidak dimuat.
      14550 / 14550.0      -> 14550.0
      '14,550'             -> 14550.0   (koma = pemisah ribuan, format ekspor PIHPS)
      '14.550' / 'Rp 14.550,00' -> 14550.0
      '-' atau kosong      -> None, 'sel kosong'
    """
    if v is None:
        return None, "sel kosong"
    if isinstance(v, bool):
        return None, "format angka tidak dikenal"
    if isinstance(v, (int, float)):
        return (float(v), None) if v > 0 else (None, "harga <= 0")
    s = str(v).strip().replace("Rp", "").replace("rp", "").replace(" ", "").replace(" ", "")
    if s.lower() in KOSONG:
        return None, "sel kosong"
    if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", s):          # 14,550 atau 14,550.00
        s = s.replace(",", "")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", s):        # 14.550 atau 14.550,00
        s = s.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d+,\d{1,2}", s):                      # 14550,5
        s = s.replace(",", ".")
    if not re.fullmatch(r"\d+(\.\d+)?", s):
        return None, "format angka tidak dikenal"
    x = float(s)
    return (x, None) if x > 0 else (None, "harga <= 0")


def norm_nama(s):
    """Normalisasi nama untuk pencocokan: huruf besar, tanpa isi kurung, spasi tunggal."""
    s = re.sub(r"\(.*?\)", "", str(s or ""))
    s = re.sub(r"^\s*\d+[.)]?\s+", "", s)          # buang nomor urut di depan, mis. '12. Kota Medan'
    return re.sub(r"\s+", " ", s).strip().upper()


def kunci_wilayah_api(nama):
    """Kunci pencocokan nama kab/kota dengan hasil API: (tipe, huruf-angka saja).

    'Kab. Bungo' -> ('KABUPATEN', 'BUNGO');  'KOTA B A T A M' -> ('KOTA', 'BATAM')
    'Kota Bau-Bau' -> ('KOTA', 'BAUBAU');    'Kota Surakarta (Solo)' -> ('KOTA', 'SURAKARTA')
    """
    s = norm_nama(nama)
    tipe = None
    for awalan, t in (("KABUPATEN ", "KABUPATEN"), ("KAB. ", "KABUPATEN"), ("KAB ", "KABUPATEN"), ("KOTA ", "KOTA")):
        if s.startswith(awalan):
            tipe, s = t, s[len(awalan):]
            break
    return tipe, re.sub(r"[^A-Z0-9]", "", s)
