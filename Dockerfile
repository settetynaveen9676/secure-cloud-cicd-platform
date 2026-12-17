FROM python:3.14-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade "setuptools>=78.1.1" && pip install --no-cache-dir -r requirements.txt

RUN groupadd --system appgroup && \
    useradd --system --create-home --home-dir /home/appuser --gid appgroup appuser

COPY --chown=appuser:appgroup app/ ./app/

USER appuser

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app.main:app"]


