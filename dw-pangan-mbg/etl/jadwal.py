"""Fungsi bantu jadwal.

PIHPS dimuat pada HARI KERJA KE-2 setiap bulan (desain bagian 5.1.3): satu hari kerja
memberi waktu data akhir bulan lalu terbit lengkap di situs PIHPS.
Hari kerja di sini = Senin s.d. Jumat. Libur nasional tidak dihitung otomatis;
kalau hari kerja ke-2 jatuh pada libur, jalankan DAG secara manual (Trigger DAG).
"""
import datetime as dt


def hari_kerja_ke(tanggal):
    """Kembalikan urutan hari kerja `tanggal` di bulannya (1, 2, ...), atau None bila Sabtu/Minggu."""
    if isinstance(tanggal, dt.datetime):
        tanggal = tanggal.date()
    if tanggal.weekday() >= 5:
        return None
    urutan = 0
    hari = tanggal.replace(day=1)
    while hari <= tanggal:
        if hari.weekday() < 5:
            urutan += 1
        hari += dt.timedelta(days=1)
    return urutan
