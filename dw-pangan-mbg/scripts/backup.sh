#!/bin/bash
# Backup DW-PANGAN-MBG: pg_dump (format custom) database dw_pangan di Laragon -> folder lokal + Silo.
# Dijalankan oleh dag_backup (di dalam container Airflow). Bisa juga manual:
#   docker compose exec airflow-scheduler bash /opt/airflow/scripts/backup.sh
# Rotasi: 7 harian, 4 mingguan (Minggu), 12 bulanan (tanggal 1), di lokal maupun di Silo.
set -euo pipefail
cd "${DW_BASE_DIR:-/opt/airflow}"

DIR="data/backup"
TGL=$(date +%Y%m%d)
NAMA="dw_pangan_$TGL.dump"
mkdir -p "$DIR/harian" "$DIR/mingguan" "$DIR/bulanan"

export PGPASSWORD="${DW_ETL_PASSWORD:?DW_ETL_PASSWORD belum diisi}"
pg_dump -h "${DW_DB_HOST:-host.docker.internal}" -p "${DW_DB_PORT:-5432}" -U etl_writer -d dw_pangan \
        -Fc -f "$DIR/harian/$NAMA"
echo "OK pg_dump -> $DIR/harian/$NAMA ($(du -h "$DIR/harian/$NAMA" | cut -f1))"

# Salinan mingguan (hari Minggu) dan bulanan (tanggal 1)
JENIS="harian"
if [ "$(date +%u)" = "7" ]; then cp "$DIR/harian/$NAMA" "$DIR/mingguan/"; JENIS="$JENIS mingguan"; fi
if [ "$(date +%d)" = "01" ]; then cp "$DIR/harian/$NAMA" "$DIR/bulanan/"; JENIS="$JENIS bulanan"; fi

# Rotasi lokal: simpan N tanggal terbaru per folder
rotasi_lokal() { # folder jumlah
  ls -1 "$1" | sed -nE 's/.*_([0-9]{8})\..*/\1/p' | sort -u -r | tail -n +$(( $2 + 1 )) |
  while read -r t; do rm -f "$1"/*_"$t".*; echo "hapus cadangan lokal lama $1/*_$t"; done
}
rotasi_lokal "$DIR/harian" 7
rotasi_lokal "$DIR/mingguan" 4
rotasi_lokal "$DIR/bulanan" 12

# Salinan ke Silo (bila SILO_ENDPOINT diisi)
if [ -n "${SILO_ENDPOINT:-}" ]; then
  for j in $JENIS; do
    python -m etl.silo unggah "${SILO_BUCKET_BACKUP:-dw-backup}" "$DIR/harian/$NAMA" "$j/$NAMA"
  done
  python -m etl.silo rotasi "${SILO_BUCKET_BACKUP:-dw-backup}" harian/ 7
  python -m etl.silo rotasi "${SILO_BUCKET_BACKUP:-dw-backup}" mingguan/ 4
  python -m etl.silo rotasi "${SILO_BUCKET_BACKUP:-dw-backup}" bulanan/ 12
fi
echo "Backup selesai."
