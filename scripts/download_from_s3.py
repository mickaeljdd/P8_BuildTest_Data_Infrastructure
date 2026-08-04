import os
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError


def download_raw_files() -> None:
    bucket = os.environ["S3_BUCKET"]
    raw_data_path = Path(os.getenv("RAW_DATA_PATH", "/tmp/raw"))
    raw_data_path.mkdir(parents=True, exist_ok=True)

    s3 = boto3.client(
        "s3",
        region_name=os.getenv("AWS_REGION", "eu-west-3"),
    )

    files = {
        "raw/infoclimat/Data_Source1_011024-071024.json":
            "Data_Source1_011024-071024.json",

        "raw/weather-underground/weather_underground_la_madeleine.xlsx":
            "weather_underground_la_madeleine.xlsx",

        "raw/weather-underground/weather_underground_ichtegem.xlsx":
            "weather_underground_ichtegem.xlsx",
    }

    for object_key, filename in files.items():
        destination = raw_data_path / filename

        try:
            print(
                f"Téléchargement de s3://{bucket}/{object_key} "
                f"vers {destination}"
            )

            s3.download_file(
                bucket,
                object_key,
                str(destination),
            )

            print(f"Fichier téléchargé : {destination}")

        except (BotoCoreError, ClientError) as error:
            raise RuntimeError(
                f"Impossible de télécharger s3://{bucket}/{object_key}"
            ) from error


if __name__ == "__main__":
    download_raw_files()