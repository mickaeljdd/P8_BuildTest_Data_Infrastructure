from __future__ import annotations

import json
import re
import sqlite3
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "greencoop_weather.db"
RAW_DIR = ROOT / "data" / "raw"
INFOCLIMAT_LOCAL = RAW_DIR / "Data_Source1_011024-071024.json"
INFOCLIMAT_URL = (
    "https://s3.eu-west-1.amazonaws.com/course.oc-static.com/projects/"
    "922_Data+Engineer/922_P8/Data_Source1_011024-071024.json"
)

WU_SOURCES = [
    {
        "station_id": "ILAMAD25",
        "source_name": "Weather Underground La Madeleine",
        "candidate_files": [
            "weather_underground_la_madeleine.xlsx",
            "Weather Underground - La Madeleine, FR.xlsx",
            "Weather+Underground+-+La+Madeleine,+FR.xlsx",
        ],
        "metadata": {
            "station_name": "La Madeleine",
            "network": "Weather Underground",
            "latitude": 50.659,
            "longitude": 3.070,
            "elevation_m": 23,
            "city": "La Madeleine",
            "state": None,
            "country": "France",
            "hardware": "other",
            "software": "EasyWeatherPro_V5.1.6",
            "is_amateur": 1,
        },
    },
    {
        "station_id": "IICHTE19",
        "source_name": "Weather Underground Ichtegem",
        "candidate_files": [
            "weather_underground_ichtegem.xlsx",
            "Weather Underground - Ichtegem, BE.xlsx",
            "Weather+Underground+-+Ichtegem,+BE.xlsx",
        ],
        "metadata": {
            "station_name": "WeerstationBS",
            "network": "Weather Underground",
            "latitude": 51.092,
            "longitude": 2.999,
            "elevation_m": 15,
            "city": "Ichtegem",
            "state": None,
            "country": "Belgium",
            "hardware": "other",
            "software": "EasyWeatherV1.6.6",
            "is_amateur": 1,
        },
    },
]


def clean_number(value: Any) -> float | None:
    if value is None or pd.isna(value):
        return None
    text = str(value).replace("\xa0", " ").strip().replace(",", ".")
    match = re.search(r"-?\d+(?:\.\d+)?", text)
    return float(match.group()) if match else None


def f_to_c(value: float | None) -> float | None:
    return None if value is None else round((value - 32) * 5 / 9, 3)


def mph_to_ms(value: float | None) -> float | None:
    return None if value is None else round(value * 0.44704, 3)


def kmh_to_ms(value: float | None) -> float | None:
    return None if value is None else round(value / 3.6, 3)


def inhg_to_hpa(value: float | None) -> float | None:
    return None if value is None else round(value * 33.8638866667, 3)


def inch_to_mm(value: float | None) -> float | None:
    return None if value is None else round(value * 25.4, 3)


def sheet_to_date(sheet_name: str) -> date:
    return datetime.strptime(sheet_name, "%d%m%y").date()


def first_existing_file(candidates: list[str]) -> Path:
    for filename in candidates:
        path = RAW_DIR / filename
        if path.exists():
            return path
    raise FileNotFoundError(
        "Aucun fichier trouvé parmi : " + ", ".join(str(RAW_DIR / x) for x in candidates)
    )


def load_weather_underground_file(path: Path, station_id: str) -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    workbook = pd.ExcelFile(path)
    for sheet in workbook.sheet_names:
        day = sheet_to_date(sheet)
        frame = pd.read_excel(path, sheet_name=sheet)
        if "Time" not in frame.columns:
            continue
        frame = frame[frame["Time"].notna()].copy()
        if frame.empty:
            continue
        frame["station_id"] = station_id
        frame["source_file"] = path.name
        frame["source_sheet"] = sheet
        frame["observed_date"] = day.isoformat()
        frame["observed_time"] = frame["Time"].apply(
            lambda value: value.strftime("%H:%M:%S")
            if hasattr(value, "strftime")
            else str(value)
        )
        frame["observed_at_local"] = (
            frame["observed_date"] + " " + frame["observed_time"]
        )
        frames.append(frame)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def load_infoclimat_payload() -> tuple[dict[str, Any], str]:
    if INFOCLIMAT_LOCAL.exists():
        with INFOCLIMAT_LOCAL.open("r", encoding="utf-8") as handle:
            return json.load(handle), INFOCLIMAT_LOCAL.name

    response = requests.get(INFOCLIMAT_URL, timeout=30)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict):
        raise ValueError("Le JSON InfoClimat doit avoir un objet à la racine.")
    return payload, INFOCLIMAT_URL


def parse_infoclimat_payload(
    payload: dict[str, Any], source_name: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    station_lookup = {
        str(station.get("id")): station
        for station in payload.get("stations", [])
        if isinstance(station, dict) and station.get("id")
    }

    observations: list[dict[str, Any]] = []
    hourly = payload.get("hourly", {})
    if not isinstance(hourly, dict):
        raise ValueError("La section 'hourly' du JSON InfoClimat est absente ou invalide.")

    for station_id, records in hourly.items():
        if not isinstance(records, list):
            continue
        for record in records:
            if not isinstance(record, dict):
                continue
            observed_at = record.get("dh_utc")
            observations.append(
                {
                    "station_id": str(record.get("id_station") or station_id),
                    "observed_at_utc": observed_at,
                    # Le fichier fournit dh_utc. On conserve le même instant ici et
                    # on garde explicitement la colonne UTC pour éviter toute ambiguïté.
                    "observed_at_local": observed_at,
                    "payload_json": json.dumps(record, ensure_ascii=False),
                    "source_file": source_name,
                }
            )

    stations: list[dict[str, Any]] = []
    for station_id, station in station_lookup.items():
        stations.append(
            {
                "station_id": station_id,
                "station_name": station.get("name"),
                "network": "InfoClimat",
                "latitude": station.get("latitude"),
                "longitude": station.get("longitude"),
                "elevation_m": station.get("elevation"),
                "city": station.get("name"),
                "state": "Hauts-de-France",
                "country": "France",
                "hardware": station.get("type"),
                "software": None,
                "is_amateur": 0,
            }
        )

    return pd.DataFrame(observations), pd.DataFrame(stations)


def create_raw_tables(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        drop table if exists raw_weather_underground_observations;
        drop table if exists raw_infoclimat_observations;
        drop table if exists raw_infoclimat_metadata;
        drop table if exists raw_source_sync_log;

        create table raw_weather_underground_observations (
          raw_id integer primary key autoincrement,
          station_id text not null,
          observed_at_local text not null,
          time text,
          temperature text,
          dew_point text,
          humidity text,
          wind text,
          speed text,
          gust text,
          pressure text,
          precip_rate text,
          precip_accum text,
          uv text,
          solar text,
          source_file text,
          source_sheet text,
          loaded_at_utc text not null
        );

        create table raw_infoclimat_observations (
          raw_id integer primary key autoincrement,
          station_id text not null,
          observed_at_utc text not null,
          observed_at_local text not null,
          payload_json text not null,
          source_file text not null,
          loaded_at_utc text not null
        );

        create table raw_infoclimat_metadata (
          metadata_key text primary key,
          payload_json text not null,
          source_file text not null,
          loaded_at_utc text not null
        );

        create table raw_source_sync_log (
          source_name text primary key,
          status text not null,
          rows_loaded integer not null,
          message text,
          loaded_at_utc text not null
        );
        """
    )


def ingest_raw(conn: sqlite3.Connection) -> pd.DataFrame:
    create_raw_tables(conn)
    loaded_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    weather_station_rows: list[dict[str, Any]] = []
    for source in WU_SOURCES:
        path = first_existing_file(source["candidate_files"])
        frame = load_weather_underground_file(path, source["station_id"])
        rows = []
        for _, record in frame.iterrows():
            rows.append(
                (
                    source["station_id"],
                    record["observed_at_local"],
                    str(record.get("Time")),
                    record.get("Temperature"),
                    record.get("Dew Point"),
                    record.get("Humidity"),
                    record.get("Wind"),
                    record.get("Speed"),
                    record.get("Gust"),
                    record.get("Pressure"),
                    record.get("Precip. Rate."),
                    record.get("Precip. Accum."),
                    record.get("UV"),
                    record.get("Solar"),
                    record.get("source_file"),
                    record.get("source_sheet"),
                    loaded_at,
                )
            )
        conn.executemany(
            """
            insert into raw_weather_underground_observations (
              station_id, observed_at_local, time, temperature, dew_point,
              humidity, wind, speed, gust, pressure, precip_rate,
              precip_accum, uv, solar, source_file, source_sheet, loaded_at_utc
            ) values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        conn.execute(
            "insert into raw_source_sync_log values (?, ?, ?, ?, ?)",
            (source["source_name"], "success", len(rows), f"xlsx parsed: {path.name}", loaded_at),
        )
        weather_station_rows.append(
            {"station_id": source["station_id"], **source["metadata"]}
        )

    payload, source_file = load_infoclimat_payload()
    info_observations, info_stations = parse_infoclimat_payload(payload, source_file)

    info_rows = [
        (
            row.station_id,
            row.observed_at_utc,
            row.observed_at_local,
            row.payload_json,
            row.source_file,
            loaded_at,
        )
        for row in info_observations.itertuples(index=False)
    ]
    conn.executemany(
        """
        insert into raw_infoclimat_observations (
          station_id, observed_at_utc, observed_at_local,
          payload_json, source_file, loaded_at_utc
        ) values (?, ?, ?, ?, ?, ?)
        """,
        info_rows,
    )

    for key in ("status", "errors", "data", "stations", "metadata"):
        conn.execute(
            "insert into raw_infoclimat_metadata values (?, ?, ?, ?)",
            (key, json.dumps(payload.get(key), ensure_ascii=False), source_file, loaded_at),
        )

    conn.execute(
        "insert into raw_source_sync_log values (?, ?, ?, ?, ?)",
        (
            "InfoClimat JSON",
            "success",
            len(info_rows),
            f"local JSON parsed: {source_file}",
            loaded_at,
        ),
    )

    return pd.concat(
        [pd.DataFrame(weather_station_rows), info_stations],
        ignore_index=True,
    )


def build_weather_underground_staging(conn: sqlite3.Connection) -> pd.DataFrame:
    raw = pd.read_sql_query(
        "select * from raw_weather_underground_observations", conn
    )
    if raw.empty:
        return pd.DataFrame()

    stg = pd.DataFrame()
    stg["raw_id"] = raw["raw_id"]
    stg["station_id"] = raw["station_id"]
    stg["observed_at_utc"] = None
    stg["observed_at_local"] = pd.to_datetime(raw["observed_at_local"])
    stg["observed_date"] = stg["observed_at_local"].dt.date.astype(str)
    stg["observed_time"] = stg["observed_at_local"].dt.strftime("%H:%M:%S")
    stg["temperature_c"] = raw["temperature"].map(lambda x: f_to_c(clean_number(x)))
    stg["dew_point_c"] = raw["dew_point"].map(lambda x: f_to_c(clean_number(x)))
    stg["relative_humidity_pct"] = raw["humidity"].map(clean_number)
    stg["wind_direction"] = raw["wind"]
    stg["wind_direction_deg"] = None
    stg["wind_speed_ms"] = raw["speed"].map(lambda x: mph_to_ms(clean_number(x)))
    stg["wind_gust_ms"] = raw["gust"].map(lambda x: mph_to_ms(clean_number(x)))
    stg["pressure_hpa"] = raw["pressure"].map(lambda x: inhg_to_hpa(clean_number(x)))
    stg["precip_rate_mm"] = raw["precip_rate"].map(lambda x: inch_to_mm(clean_number(x)))
    stg["precip_accum_mm"] = raw["precip_accum"].map(lambda x: inch_to_mm(clean_number(x)))
    stg["uv_index"] = raw["uv"].map(clean_number)
    stg["solar_wm2"] = raw["solar"].map(clean_number)
    stg["visibility_m"] = None
    stg["snow_depth_cm"] = None
    stg["cloud_cover_oktas"] = None
    stg["present_weather_code"] = None
    stg["source_system"] = "Weather Underground"
    stg["loaded_at_utc"] = raw["loaded_at_utc"]
    return stg


def build_infoclimat_staging(conn: sqlite3.Connection) -> pd.DataFrame:
    raw = pd.read_sql_query("select * from raw_infoclimat_observations", conn)
    if raw.empty:
        return pd.DataFrame()

    records = raw["payload_json"].map(json.loads)
    stg = pd.DataFrame()
    stg["raw_id"] = raw["raw_id"]
    stg["station_id"] = raw["station_id"]
    stg["observed_at_utc"] = pd.to_datetime(raw["observed_at_utc"])
    stg["observed_at_local"] = pd.to_datetime(raw["observed_at_local"])
    stg["observed_date"] = stg["observed_at_local"].dt.date.astype(str)
    stg["observed_time"] = stg["observed_at_local"].dt.strftime("%H:%M:%S")
    stg["temperature_c"] = records.map(lambda x: clean_number(x.get("temperature")))
    stg["dew_point_c"] = records.map(lambda x: clean_number(x.get("point_de_rosee")))
    stg["relative_humidity_pct"] = records.map(lambda x: clean_number(x.get("humidite")))
    stg["wind_direction"] = None
    stg["wind_direction_deg"] = records.map(lambda x: clean_number(x.get("vent_direction")))
    stg["wind_speed_ms"] = records.map(lambda x: kmh_to_ms(clean_number(x.get("vent_moyen"))))
    stg["wind_gust_ms"] = records.map(lambda x: kmh_to_ms(clean_number(x.get("vent_rafales"))))
    stg["pressure_hpa"] = records.map(lambda x: clean_number(x.get("pression")))
    stg["precip_rate_mm"] = records.map(lambda x: clean_number(x.get("pluie_1h")))
    stg["precip_accum_mm"] = records.map(lambda x: clean_number(x.get("pluie_3h")))
    stg["uv_index"] = None
    stg["solar_wm2"] = None
    stg["visibility_m"] = records.map(lambda x: clean_number(x.get("visibilite")))
    stg["snow_depth_cm"] = records.map(lambda x: clean_number(x.get("neige_au_sol")))
    stg["cloud_cover_oktas"] = records.map(lambda x: clean_number(x.get("nebulosite")))
    stg["present_weather_code"] = records.map(lambda x: clean_number(x.get("temps_omm")))
    stg["source_system"] = "InfoClimat"
    stg["loaded_at_utc"] = raw["loaded_at_utc"]
    return stg


def transform(conn: sqlite3.Connection, stations: pd.DataFrame) -> None:
    conn.executescript(
        """
        drop table if exists stg_weather_underground;
        drop table if exists stg_infoclimat;
        drop table if exists int_weather_observations_unified;
        drop table if exists dim_weather_stations;
        drop table if exists dim_dates;
        drop table if exists dim_times;
        drop table if exists fact_weather_observations;
        drop table if exists data_quality_report;
        """
    )

    stations = stations.drop_duplicates(subset=["station_id"]).reset_index(drop=True)
    stations.insert(0, "station_sk", range(1, len(stations) + 1))
    stations.to_sql("dim_weather_stations", conn, index=False, if_exists="replace")

    stg_wu = build_weather_underground_staging(conn)
    stg_info = build_infoclimat_staging(conn)
    stg_wu.to_sql("stg_weather_underground", conn, index=False, if_exists="replace")
    stg_info.to_sql("stg_infoclimat", conn, index=False, if_exists="replace")

    unified = pd.concat([stg_wu, stg_info], ignore_index=True)
    # Conversion des Timestamp en chaînes ISO pour SQLite
    for col in ["observed_at_local", "observed_at_utc"]:
        if col in unified.columns:
            unified[col] = unified[col].astype(str)
    unified.to_sql(
        "int_weather_observations_unified", conn, index=False, if_exists="replace"
    )

    unique_dates = sorted(unified["observed_date"].dropna().unique())
    dim_dates = pd.DataFrame(
        [
            {
                "date_sk": int(day.replace("-", "")),
                "date_day": day,
                "year": int(day[:4]),
                "month": int(day[5:7]),
                "day": int(day[8:10]),
                "weekday": datetime.fromisoformat(day).strftime("%A"),
            }
            for day in unique_dates
        ]
    )
    dim_dates.to_sql("dim_dates", conn, index=False, if_exists="replace")

    unique_times = sorted(unified["observed_time"].dropna().unique())
    dim_times = pd.DataFrame(
        [
            {
                "time_sk": int(value.replace(":", "")),
                "time_value": value,
                "hour": int(value[:2]),
                "minute": int(value[3:5]),
                "second": int(value[6:8]),
            }
            for value in unique_times
        ]
    )
    dim_times.to_sql("dim_times", conn, index=False, if_exists="replace")

    station_keys = stations[["station_sk", "station_id"]]
    fact = unified.merge(station_keys, on="station_id", how="left")
    fact["date_sk"] = fact["observed_date"].str.replace("-", "").astype(int)
    fact["time_sk"] = fact["observed_time"].str.replace(":", "").astype(int)
    fact["observation_id"] = fact.apply(
        lambda row: f"{row.station_id}_{pd.Timestamp(row.observed_at_local).isoformat()}",
        axis=1,
    )

    fact_columns = [
        "observation_id",
        "station_sk",
        "date_sk",
        "time_sk",
        "observed_at_utc",
        "observed_at_local",
        "temperature_c",
        "dew_point_c",
        "relative_humidity_pct",
        "wind_direction",
        "wind_direction_deg",
        "wind_speed_ms",
        "wind_gust_ms",
        "pressure_hpa",
        "precip_rate_mm",
        "precip_accum_mm",
        "uv_index",
        "solar_wm2",
        "visibility_m",
        "snow_depth_cm",
        "cloud_cover_oktas",
        "present_weather_code",
        "source_system",
        "loaded_at_utc",
    ]
    # Conversion des Timestamp en chaînes ISO pour SQLite
    for col in ["observed_at_local", "observed_at_utc"]:
        if col in fact.columns:
            fact[col] = fact[col].astype(str)
    fact[fact_columns].to_sql(
        "fact_weather_observations", conn, index=False, if_exists="replace"
    )

    conn.executescript(
        """
        create unique index if not exists ux_dim_weather_stations_station_id
          on dim_weather_stations(station_id);
        create unique index if not exists ux_fact_weather_observation_id
          on fact_weather_observations(observation_id);
        create index if not exists ix_fact_station_date
          on fact_weather_observations(station_sk, date_sk);
        create index if not exists ix_fact_date_time
          on fact_weather_observations(date_sk, time_sk);
        """
    )

    metrics = {
        "row_count": conn.execute(
            "select count(*) from fact_weather_observations"
        ).fetchone()[0],
        "infoclimat_row_count": conn.execute(
            "select count(*) from fact_weather_observations where source_system='InfoClimat'"
        ).fetchone()[0],
        "duplicate_observation_keys": conn.execute(
            """
            select count(*) from (
              select observation_id
              from fact_weather_observations
              group by observation_id
              having count(*) > 1
            )
            """
        ).fetchone()[0],
        "invalid_temperature_range": conn.execute(
            """
            select count(*) from fact_weather_observations
            where temperature_c < -50 or temperature_c > 60
            """
        ).fetchone()[0],
        "invalid_humidity_range": conn.execute(
            """
            select count(*) from fact_weather_observations
            where relative_humidity_pct < 0 or relative_humidity_pct > 100
            """
        ).fetchone()[0],
        "negative_wind_speed": conn.execute(
            """
            select count(*) from fact_weather_observations
            where wind_speed_ms < 0 or wind_gust_ms < 0
            """
        ).fetchone()[0],
        "missing_station_fk": conn.execute(
            "select count(*) from fact_weather_observations where station_sk is null"
        ).fetchone()[0],
    }

    thresholds = {
        "row_count": 0,
        "infoclimat_row_count": 0,
        "duplicate_observation_keys": 0,
        "invalid_temperature_range": 0,
        "invalid_humidity_range": 0,
        "negative_wind_speed": 0,
        "missing_station_fk": 0,
    }

    quality_rows = []
    for name, value in metrics.items():
        threshold = thresholds[name]
        is_count_metric = name in {"row_count", "infoclimat_row_count"}
        status = "pass" if (value > threshold if is_count_metric else value == threshold) else "fail"
        quality_rows.append(
            {
                "metric_name": name,
                "metric_value": int(value),
                "threshold": threshold,
                "status": status,
            }
        )
    pd.DataFrame(quality_rows).to_sql(
        "data_quality_report", conn, index=False, if_exists="replace"
    )


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:
        stations = ingest_raw(conn)
        transform(conn, stations)
        conn.commit()

        total = conn.execute(
            "select count(*) from fact_weather_observations"
        ).fetchone()[0]
        info = conn.execute(
            "select count(*) from fact_weather_observations where source_system='InfoClimat'"
        ).fetchone()[0]
        wu = total - info

    print(f"ELT terminé : {DB_PATH}")
    print(f"Weather Underground : {wu} lignes")
    print(f"InfoClimat : {info} lignes")
    print(f"Total : {total} lignes")


if __name__ == "__main__":
    main()