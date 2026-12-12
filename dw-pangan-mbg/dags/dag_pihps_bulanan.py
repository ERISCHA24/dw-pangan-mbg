"""E-01 PIHPS: muat 10 file Excel PIHPS pada hari kerja ke-2 setiap bulan, 10.00 WIB.

Alur: cek hari kerja ke-2 -> muat Excel dari data/inbox/pihps -> perbarui view mart
-> perbarui snapshot dashboard Streamlit.
File Excel diunduh manual dari situs PIHPS dan diletakkan di data/inbox/pihps sebelum pukul 10.00.
File yang isinya sama dengan yang sudah pernah dimuat dilewati otomatis (cek checksum).
"""
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import ShortCircuitOperator

from dw_umum import ETL, MULAI, args_default, hari_kerja_kedua

with DAG(
    dag_id="dag_pihps_bulanan",
    description="Muat harga PIHPS (10 komoditas) ke fact_harga_pangan",
    schedule="0 10 * * 1-5",          # tiap hari kerja 10.00; task pertama menyaring hari kerja ke-2
    start_date=MULAI,
    catchup=False,
    max_active_runs=1,
    default_args=args_default(retries=3, jeda_menit=30),
    tags=["dw-pangan", "E-01", "bulanan"],
) as dag:
    cek = ShortCircuitOperator(task_id="cek_hari_kerja_ke2", python_callable=hari_kerja_kedua)
    muat = BashOperator(task_id="muat_pihps", bash_command=ETL + "pihps")
    mart = BashOperator(task_id="perbarui_mart", bash_command=ETL + "mart")
    snap = BashOperator(task_id="perbarui_snapshot_dashboard", bash_command=ETL + "snapshot")
    cek >> muat >> mart >> snap
