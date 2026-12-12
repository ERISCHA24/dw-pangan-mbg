"""Cadangan harian 01.00 WIB: pg_dump database dw_pangan di Laragon.
Lokal + Silo (bucket dw-backup). Rotasi: 7 harian, 4 mingguan, 12 bulanan. Lihat scripts/backup.sh."""
from airflow import DAG
from airflow.operators.bash import BashOperator

from dw_umum import MULAI, args_default

with DAG(
    dag_id="dag_backup",
    description="Backup dw_pangan dan landing zone",
    schedule="0 1 * * *",
    start_date=MULAI,
    catchup=False,
    default_args=args_default(retries=1, jeda_menit=10),
    tags=["dw-pangan", "backup", "harian"],
) as dag:
    # spasi di akhir mencegah Airflow menganggap ".sh" sebagai file template Jinja
    BashOperator(task_id="backup", bash_command="bash /opt/airflow/scripts/backup.sh ")
