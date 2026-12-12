"""Kelas dasar proses extract (lihat class diagram di dokumen desain).

BaseExtractor  -> alur umum: fetch() -> simpan ke landing zone -> catat log -> ExtractResult
FileExtractor  -> sumber berupa file (Excel/CSV) di folder inbox
ApiExtractor   -> sumber berupa REST API (JSON)
"""
from dataclasses import dataclass, field
from pathlib import Path

from .. import landing
from ..logger import sha256_file


@dataclass
class ExtractResult:
    batch_id: str
    source_code: str
    raw_path: str
    checksum: str
    status: str                 # SUCCESS / SKIPPED / FAILED
    objek: str = ""
    payload: object = None      # isi yang sudah dibaca (opsional)
    pesan: str = ""


class BaseExtractor:
    source_code = "BASE"
    landing_folder = "base"

    def __init__(self, batch_id, logger=None):
        self.batch_id = batch_id
        self.logger = logger

    def run(self):
        raise NotImplementedError


class FileExtractor(BaseExtractor):
    """Mengambil file dari folder inbox, menyalinnya ke landing zone, dan menghitung checksum."""
    pattern = "*.*"

    def __init__(self, batch_id, inbox, logger=None, force=False):
        super().__init__(batch_id, logger)
        self.inbox = Path(inbox)
        self.force = force

    def files(self):
        return sorted(p for p in self.inbox.glob(self.pattern) if p.is_file() and not p.name.startswith(("~$", ".")))

    def run(self):
        hasil = []
        for path in self.files():
            checksum = sha256_file(path)
            if self.logger and not self.force and self.logger.already_loaded(checksum):
                hasil.append(ExtractResult(self.batch_id, self.source_code, "", checksum, "SKIPPED", path.name,
                                           pesan="file sama sudah pernah dimuat"))
                continue
            raw = landing.simpan_file(path, self.landing_folder)
            hasil.append(ExtractResult(self.batch_id, self.source_code, landing.uri(raw), checksum, "SUCCESS", path.name,
                                       payload=raw))
        return hasil


class ApiExtractor(BaseExtractor):
    """Memanggil REST API dengan retry. Subclass mengisi base_url dan endpoint."""
    base_url = ""

    def get_json(self, endpoint, timeout=30, retry=3, delay=1.0):
        import time
        import requests
        last = None
        for i in range(retry):
            try:
                r = requests.get(self.base_url + endpoint, timeout=timeout)
                r.raise_for_status()
                return r.json(), r.content
            except Exception as e:      # jaringan putus, 5xx, dll.
                last = e
                time.sleep(delay * (i + 1))
        raise RuntimeError("Gagal memanggil API %s%s: %s" % (self.base_url, endpoint, last))
