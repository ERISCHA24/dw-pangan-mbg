"""Akses database PostgreSQL untuk ETL (memakai psycopg2)."""
import csv
import io
from contextlib import contextmanager

import psycopg2

from . import config


@contextmanager
def connect():
    """Membuka koneksi ke DW; commit otomatis jika blok selesai tanpa error."""
    conn = psycopg2.connect(config.DW_DSN)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def execute(conn, sql, params=None):
    with conn.cursor() as cur:
        cur.execute(sql, params)


def fetchall(conn, sql, params=None):
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def fetchone(conn, sql, params=None):
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchone()


def run_sql_file(conn, path):
    """Menjalankan satu file .sql utuh (DDL, view, dll.)."""
    with open(path, encoding="utf-8") as f:
        sql = f.read()
    with conn.cursor() as cur:
        cur.execute(sql)


def copy_rows(conn, table, columns, rows):
    """Memuat banyak baris sekaligus dengan perintah COPY (jauh lebih cepat dari INSERT satu per satu)."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    for r in rows:
        w.writerow(["\\N" if v is None else v for v in r])
    buf.seek(0)
    sql = "COPY %s (%s) FROM STDIN WITH (FORMAT csv, NULL '\\N')" % (table, ", ".join(columns))
    with conn.cursor() as cur:
        cur.copy_expert(sql, buf)
    return len(rows)


def copy_out(conn, sql, fileobj):
    """Menulis hasil query ke file (format CSV dengan judul kolom) memakai COPY ... TO STDOUT."""
    with conn.cursor() as cur:
        cur.copy_expert("COPY (%s) TO STDOUT WITH (FORMAT csv, HEADER true)" % sql, fileobj)
