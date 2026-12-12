"""E-03 API wilayah: tiap 2 Januari 09.00 WIB mengisi kode_kemendagri kab/kota.
Jika API tidak bisa dihubungi, ETL otomatis memakai cache di data/inbox/api_wilayah_cache."""
from airflow import DAG
from airflow.operators.bash import BashOperator

from dw_umum import ETL, MULAI, args_default

with DAG(
    dag_id="dag_wilayah_api",
    description="Perbarui kode wilayah Kemendagri dari API",
    schedule="0 9 2 1 *",
    start_date=MULAI,
    catchup=False,
    default_args=args_default(retries=3, jeda_menit=30),
    tags=["dw-pangan", "E-03", "tahunan"],
) as dag:
    BashOperator(task_id="muat_wilayah_api", bash_command=ETL + "wilayah-api")
