# Read-only web application (FastAPI + plain HTML/JS). Small image, non-root user.
FROM python:3.12-slim

COPY requirements-app.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements-app.txt \
 && useradd --create-home --uid 10001 app

USER app
WORKDIR /srv
COPY --chown=app app /srv/app

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request,sys; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4)" || exit 1
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
