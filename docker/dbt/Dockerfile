# Stand-alone dbt container: `docker compose run --rm dbt build`
FROM python:3.12-slim

COPY requirements-dbt.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements-dbt.txt \
 && useradd --create-home dbt

USER dbt
WORKDIR /dbt
ENV DBT_PROFILES_DIR=/dbt \
    DBT_TARGET_PATH=/tmp/dbt_target \
    DBT_LOG_PATH=/tmp/dbt_logs
ENTRYPOINT ["dbt"]
CMD ["--version"]
