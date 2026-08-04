import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / "data" / "greencoop_weather.db"
with sqlite3.connect(DB) as conn:
    for name, value, threshold, status in conn.execute("select metric_name, metric_value, threshold, status from data_quality_report"):
        print(f"{status.upper():4} | {name:32} | value={value} threshold={threshold}")
