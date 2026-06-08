import os
import time
import requests

NGINX_HOST = os.getenv("NGINX_HOST", "nginx")
INTERVAL_SECONDS = int(os.getenv("SENSOR_INTERVAL_SECONDS", "30"))
CITIES = ["Tegucigalpa", "San Pedro Sula"]


def consulta_temperatura(ciudad):
    url = f"http://{NGINX_HOST}:8080/temperature"
    try:
        response = requests.get(url, params={"ciudad": ciudad}, timeout=15)
        response.raise_for_status()
        data = response.json()
        print(f"[SENSOR] {ciudad} -> {data}")
    except requests.RequestException as ex:
        print(f"[SENSOR] Error consultando {ciudad}: {ex}")


if __name__ == "__main__":
    print("Iniciando simulador de sensores climáticos")
    print(f"Enviando lecturas cada {INTERVAL_SECONDS} segundos")
    while True:
        for ciudad in CITIES:
            consulta_temperatura(ciudad)
            time.sleep(2)
        time.sleep(INTERVAL_SECONDS)
