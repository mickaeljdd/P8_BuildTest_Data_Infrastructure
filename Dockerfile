FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir boto3 dbt-core dbt-sqlite meltano

COPY . .

ENV AWS_REGION=eu-west-1
ENV S3_BUCKET=greencoop-forecast-mickael-darmon
ENV RAW_DATA_PATH=/app/data/raw
ENV SQLITE_PATH=/app/data/greencoop_weather.db

CMD ["sh", "-c", "python scripts/download_from_s3.py && python scripts/run_elt.py && python scripts/validate.py"]