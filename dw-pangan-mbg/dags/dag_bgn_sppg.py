"""E-02 SPPG BGN: setiap Senin 08.00 WIB memuat CSV SPPG dari data/inbox/sppg.
Snapshot baru hanya dimuat jika file-nya baru/berubah (cek checksum)."""
from airflow import DAG
from airflow.operators.bash import BashOperator

from dw_umum import ETL, MULAI, args_default

with DAG(
    dag_id="dag_bgn_sppg",
    description="Muat snapshot jumlah SPPG ke fact_sppg_snapshot",
    schedule="0 8 * * 1",
    start_date=MULAI,
    catchup=False,
    max_active_runs=1,
    default_args=args_default(retries=3, jeda_menit=60),
    tags=["dw-pangan", "E-02", "mingguan"],
) as dag:
    muat = BashOperator(task_id="muat_sppg", bash_command=ETL + "sppg")
    mart = BashOperator(task_id="perbarui_mart", bash_command=ETL + "mart")
    snap = BashOperator(task_id="perbarui_snapshot_dashboard", bash_command=ETL + "snapshot")
    muat >> mart >> snap
