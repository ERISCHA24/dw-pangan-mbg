"""Extractor untuk setiap sumber data DW-PANGAN-MBG."""
import json
import time

from .. import config, landing
from .base import FileExtractor, ApiExtractor, ExtractResult
from ..logger import sha256_file


class PihpsExcelExtractor(FileExtractor):
    """E-01: file Excel ekspor PIHPS yang diunduh dari https://www.bi.go.id/hargapangan"""
    source_code = "PIHPS"
    landing_folder = "pihps"
    pattern = "*.xlsx"


class SppgCsvExtractor(FileExtractor):
    """E-02: CSV hasil scraping jumlah SPPG (per provinsi atau nasional)"""
    source_code = "BGN"
    landing_folder = "bgn"
    pattern = "*.csv"


class ExcelReferenceExtractor(FileExtractor):
    """I-01, I-02: file Excel referensi internal (acuan harga, pemetaan wilayah, referensi umum)"""
    source_code = "REFERENSI"
    landing_folder = "internal"
    pattern = "*.xlsx"


class WilayahApiExtractor(ApiExtractor):
    """E-03: API Wilayah Indonesia, GET regencies/{id_provinsi}.json"""
    source_code = "API-WIL"
    landing_folder = "api_wilayah"
    base_url = config.API_WILAYAH_BASE

    def __init__(self, batch_id, province_ids, offline=False, logger=None):
        super().__init__(batch_id, logger)
        self.province_ids = province_ids
        self.offline = offline

    def run(self):
        hasil = []
        for pid in self.province_ids:
            endpoint = "regencies/%s.json" % pid
            cache = config.API_CACHE / ("regencies_%s.json" % pid)
            pesan = ""
            try:
                if self.offline:
                    raise RuntimeError("mode offline")
                data, raw = self.get_json(endpoint, config.API_TIMEOUT, config.API_RETRY, config.API_DELAY_SEC)
                time.sleep(config.API_DELAY_SEC)        # sopan terhadap server API
            except Exception as e:
                if not cache.exists():
                    hasil.append(ExtractResult(self.batch_id, self.source_code, "", "", "FAILED", endpoint, pesan=str(e)))
                    continue
                raw = cache.read_bytes()
                data = json.loads(raw)
                pesan = "memakai cache lokal (%s)" % e
            path = landing.simpan_bytes(raw, "regencies_%s.json" % pid, self.landing_folder)
            hasil.append(ExtractResult(self.batch_id, self.source_code, landing.uri(path), sha256_file(path), "SUCCESS",
                                       endpoint, payload=data, pesan=pesan))
        return hasil
