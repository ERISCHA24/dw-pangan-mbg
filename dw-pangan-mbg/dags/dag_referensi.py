"""I-01/I-02 Referensi internal: tiap Senin 07.00 WIB memeriksa 3 file Excel di data/referensi.
Hanya dimuat ulang bila isi file berubah (cek checksum)."""
from airflow import DAG
from airflow.operators.bash import BashOperator

from dw_umum import ETL, MULAI, args_default

with DAG(
    dag_id="dag_referensi",
    description="Muat ulang dimensi dari Excel referensi bila berubah",
    schedule="0 7 * * 1",
    start_date=MULAI,
    catchup=False,
    default_args=args_default(retries=0, jeda_menit=5),
    tags=["dw-pangan", "I-01", "mingguan"],
) as dag:
    ref = BashOperator(task_id="muat_referensi", bash_command=ETL + "referensi")
    mart = BashOperator(task_id="perbarui_mart", bash_command=ETL + "mart")
    ref >> mart
