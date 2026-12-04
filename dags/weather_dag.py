import sys
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

sys.path.insert(0, "/opt/airflow/src")

from pipeline import build_clean, build_mart, run_load_raw  # noqa: E402

default_args = {
    "owner": "airflow",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="sl_weather_airquality",
    default_args=default_args,
    start_date=datetime(2026, 12, 1),
    schedule="@daily",
    catchup=False,
    tags=["weather", "airquality"],
) as dag:
    load_raw_task = PythonOperator(task_id="load_raw", python_callable=run_load_raw)
    clean_task = PythonOperator(task_id="build_clean", python_callable=build_clean)
    mart_task = PythonOperator(task_id="build_mart", python_callable=build_mart)

    load_raw_task >> clean_task >> mart_task