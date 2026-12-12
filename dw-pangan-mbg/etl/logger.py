"""EtlLogger: mencatat setiap proses ke meta.etl_log dan data ditolak ke meta.reject_log."""
import datetime as dt
import hashlib

from . import db


def new_batch_id(source_code):
    """Contoh: 20261102-1015-PIHPS"""
    return "%s-%s" % (dt.datetime.now().strftime("%Y%m%d-%H%M%S"), source_code)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class EtlLogger:
    def __init__(self, conn, batch_id, source_code):
        self.conn, self.batch_id, self.source_code = conn, batch_id, source_code

    def start(self, objek, raw_path=None, checksum=None):
        row = db.fetchone(self.conn,
            "INSERT INTO meta.etl_log (batch_id, source_code, objek, raw_path, checksum, status) "
            "VALUES (%s, %s, %s, %s, %s, 'RUNNING') RETURNING log_id",
            (self.batch_id, self.source_code, objek, raw_path, checksum))
        return row[0]

    def finish(self, log_id, status, row_count=None, reject_count=None, pesan=None):
        db.execute(self.conn,
            "UPDATE meta.etl_log SET status=%s, row_count=%s, reject_count=%s, pesan=%s, finished_at=now() "
            "WHERE log_id=%s", (status, row_count, reject_count, pesan, log_id))

    def already_loaded(self, checksum):
        """True jika file dengan checksum yang sama sudah pernah dimuat sukses (tidak dimuat ulang)."""
        row = db.fetchone(self.conn,
            "SELECT 1 FROM meta.etl_log WHERE source_code=%s AND checksum=%s AND status='SUCCESS' LIMIT 1",
            (self.source_code, checksum))
        return row is not None

    def reject(self, rejects):
        """rejects: list of (objek, alasan, data_asli)"""
        if not rejects:
            return 0
        rows = [(self.batch_id, self.source_code, o, a, d) for o, a, d in rejects]
        return db.copy_rows(self.conn, "meta.reject_log",
                            ["batch_id", "source_code", "objek", "alasan", "data_asli"], rows)
