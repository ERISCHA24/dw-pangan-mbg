"""Cek kualitas data (kelengkapan, harga tidak wajar, lonjakan, dll.) hari kerja ke-2, 14.00 WIB.
Hasil tersimpan di meta.dq_result. Task gagal bila ada cek berstatus GAGAL."""
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import ShortCircuitOperator

from dw_umum import ETL, MULAI, args_default, hari_kerja_kedua

with DAG(
    dag_id="dag_dq_bulanan",
    description="Cek kualitas data DW setelah ETL PIHPS",
    schedule="0 14 * * 1-5",
    start_date=MULAI,
    catchup=False,
    max_active_runs=1,
    default_args=args_default(retries=1, jeda_menit=15),
    tags=["dw-pangan", "kualitas-data", "bulanan"],
) as dag:
    cek = ShortCircuitOperator(task_id="cek_hari_kerja_ke2", python_callable=hari_kerja_kedua)
    dq = BashOperator(task_id="cek_kualitas", bash_command=ETL + "dq")
    cek >> dq
