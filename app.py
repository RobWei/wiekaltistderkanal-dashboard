from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from influxdb_client_3 import InfluxDBClient3
from datetime import datetime

from dotenv import load_dotenv
import os

load_dotenv()

INFLUX_HOST = os.getenv("INFLUX_HOST")
INFLUX_DATABASE = os.getenv("INFLUX_DATABASE")
INFLUX_TOKEN = os.getenv("INFLUX_TOKEN")

if not all([
    INFLUX_HOST,
    INFLUX_DATABASE,
    INFLUX_TOKEN
]):
    raise RuntimeError(
        "INFLUX_HOST, INFLUX_DATABASE oder "
        "INFLUX_TOKEN fehlen in der .env"
    )

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

client = InfluxDBClient3(
    host=INFLUX_HOST,
    database=INFLUX_DATABASE,
    token=INFLUX_TOKEN
)

@app.get("/")
def index():
    return FileResponse("static/index.html")

def get_interval(period):
    return {
        "24h": "24 hours",
        "30d": "30 days",
        "90d": "90 days",
        "1y": "1 year",
        "2y": "2 years"
    }.get(period)

@app.get("/api/current")
def current():

    sql = """
    SELECT temperature,time
    FROM ttn
    ORDER BY time DESC
    LIMIT 1
    """

    table = client.query(sql)

    df = table.to_pandas()

    if df.empty:
        return {
            "temperature": None,
            "timestamp": None
        }

    return {
        "temperature": float(df.iloc[0]["temperature"]),
        "timestamp": df.iloc[0]["time"].isoformat()
    }

@app.get("/api/history")
def history(range: str = "24h"):

    if range == "all":

        sql = """
        SELECT time, temperature
        FROM ttn
        ORDER BY time
        """

    else:

        interval = get_interval(range)

        sql = f"""
        SELECT time, temperature
        FROM ttn
        WHERE time > now() - INTERVAL '{interval}'
        ORDER BY time
        """

    table = client.query(sql)

    df = table.to_pandas()

    return [
        {
            "time": row["time"].isoformat(),
            "temperature": float(row["temperature"])
        }
        for _, row in df.iterrows()
    ]
