# Official Apache Airflow image + dbt in its own virtualenv.
# dbt lives in a separate venv so that its dependencies never conflict with Airflow's.
FROM apache/airflow:2.11.0-python3.12

COPY requirements.txt requirements-dbt.txt /tmp/

# The named volume mounted on /opt/airflow/data takes the owner of this folder: without it
# Docker creates it as root and the non-root airflow user cannot download anything.
USER root
RUN mkdir -p /opt/airflow/data && chown airflow /opt/airflow/data
USER airflow

RUN python -m venv /home/airflow/dbt-venv \
 && /home/airflow/dbt-venv/bin/pip install --no-cache-dir -r /tmp/requirements-dbt.txt \
 && pip install --no-cache-dir -r /tmp/requirements.txt
