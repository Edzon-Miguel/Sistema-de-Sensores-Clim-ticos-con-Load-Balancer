import os
import time
import requests
import pymysql
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)

CITY_COORDINATES = {
    "tegucigalpa": {
        "ciudad": "Tegucigalpa",
        "latitud": 14.0818,
        "longitud": -87.2068,
    },
    "san pedro sula": {
        "ciudad": "San Pedro Sula",
        "latitud": 15.5000,
        "longitud": -88.0333,
    },
}

CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "30"))
cache = {}

DB_HOST = os.getenv("DB_HOST", "mysql")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "clima_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "clima_pass")
DB_NAME = os.getenv("DB_NAME", "clima")
INSTANCE_NAME = os.getenv("INSTANCE_NAME", "API")

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


def get_db_connection():
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )


def fetch_open_meteo(city_key):
    now = time.time()
    cached = cache.get(city_key)
    if cached and now - cached["timestamp"] < CACHE_TTL_SECONDS:
        return cached["data"]

    location = CITY_COORDINATES[city_key]
    response = requests.get(
        OPEN_METEO_URL,
        params={
            "latitude": location["latitud"],
            "longitude": location["longitud"],
            "current_weather": True,
            "temperature_unit": "celsius",
        },
        timeout=10,
    )
    response.raise_for_status()
    payload = response.json()
    current = payload.get("current_weather")
    if not current or "temperature" not in current:
        raise ValueError("No se recibió temperatura desde Open-Meteo")

    output = {
        "ciudad": location["ciudad"],
        "temperatura": float(current["temperature"]),
        "unidad": "C",
        "latitud": float(location["latitud"]),
        "longitud": float(location["longitud"]),
        "fecha_hora": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        "instancia": INSTANCE_NAME,
    }
    cache[city_key] = {"timestamp": now, "data": output}
    return output


def save_reading(data):
    with get_db_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO lecturas (ciudad, temperatura, fecha_hora, unidad, latitud, longitud, instancia_api) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    data["ciudad"],
                    data["temperatura"],
                    data["fecha_hora"],
                    data["unidad"],
                    data["latitud"],
                    data["longitud"],
                    data["instancia"],
                ),
            )


@app.route("/temperature", methods=["GET"])
def temperature():
    ciudad = request.args.get("ciudad", "").strip().lower()
    if ciudad not in CITY_COORDINATES:
        return jsonify({"error": "Parámetro 'ciudad' inválido. Use Tegucigalpa o San Pedro Sula."}), 400

    try:
        lectura = fetch_open_meteo(ciudad)
        save_reading(lectura)
        return jsonify(lectura)
    except Exception as ex:
        return jsonify({"error": str(ex)}), 500


@app.route("/historial/<ciudad>", methods=["GET"])
def historial(ciudad):
    ciudad_normalizada = ciudad.strip().lower()
    found = None
    for key, value in CITY_COORDINATES.items():
        if ciudad_normalizada == key or ciudad_normalizada == value["ciudad"].lower():
            found = value["ciudad"]
            break
    if not found:
        return jsonify({"error": "Ciudad desconocida. Use Tegucigalpa o San Pedro Sula."}), 400

    with get_db_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, ciudad, temperatura, fecha_hora, unidad, latitud, longitud, instancia_api FROM lecturas WHERE ciudad = %s ORDER BY fecha_hora ASC",
                (found,),
            )
            rows = cursor.fetchall()
    return jsonify(rows)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "instancia": INSTANCE_NAME})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
