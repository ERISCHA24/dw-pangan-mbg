# Image Airflow untuk DW-PANGAN-MBG: Airflow 2.11.0 + Python 3.12 + pg_dump 18 + pustaka ETL
FROM apache/airflow:2.11.0-python3.12

USER root
# pg_dump 18 bisa mencadangkan server PostgreSQL 12 s.d. 18, jadi cocok dengan versi apa pun di Laragon.
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl ca-certificates gnupg \
 && install -d /usr/share/postgresql-common/pgdg \
 && curl -fsSL -o /usr/share/postgresql-common/pgdg/apt.postgresql.org.asc https://www.postgresql.org/media/keys/ACCC4CF8.asc \
 && echo "deb [signed-by=/usr/share/postgresql-common/pgdg/apt.postgresql.org.asc] https://apt.postgresql.org/pub/repos/apt $(. /etc/os-release && echo $VERSION_CODENAME)-pgdg main" \
      > /etc/apt/sources.list.d/pgdg.list \
 && apt-get update \
 && apt-get install -y --no-install-recommends postgresql-client-18 \
 && apt-get clean && rm -rf /var/lib/apt/lists/*

USER airflow
COPY requirements.txt /requirements.txt
# Versi Airflow dikunci agar pip tidak menaikkan/menurunkan Airflow saat memasang pustaka lain
RUN pip install --no-cache-dir "apache-airflow==2.11.0" -r /requirements.txt
