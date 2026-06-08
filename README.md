# Sistema de Sensores Climáticos con Load Balancer

Proyecto universitario completo que simula sensores climáticos en Tegucigalpa y San Pedro Sula, con:

- Nginx Load Balancer
- 3 instancias de API Flask
- Consumo real de Open-Meteo
- Persistencia en MySQL
- Simulador de sensores IoT
- Análisis en Jupyter Notebook
- Cache de lecturas en las APIs
- Endpoint de historial por ciudad

## Estructura del proyecto

```
SistemaSensoresClimaticos/
│
├── api/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── nginx/
│   └── nginx.conf
│
├── sensor/
│   ├── sensor.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── database/
│   └── init.sql
│
├── notebook/
│   ├── analisis.ipynb
│   ├── Dockerfile
│   └── requirements.txt
│
├── docker-compose.yml
├── README.md
└── arquitectura.drawio
```

## Requisitos

- Docker
- Docker Compose
- Python 3.11 (solo para lectura de código, no para ejecución local obligatoria)

## Instalación y ejecución

Desde la carpeta del proyecto:

```bash
docker compose up --build
```

Este comando levantará:

- MySQL en `mysql:3306`
- API-1, API-2, API-3
- Nginx en `localhost:8080`
- Sensor simulado generando lecturas periódicas
- Jupyter Notebook en `localhost:8888`

## Endpoints disponibles

### Nginx Load Balancer

- `http://localhost:8080/temperature?ciudad=Tegucigalpa`
- `http://localhost:8080/temperature?ciudad=San%20Pedro%20Sula`

### Historial por ciudad

- `http://localhost:8080/historial/Tegucigalpa`
- `http://localhost:8080/historial/San%20Pedro%20Sula`

### Health check

- `http://localhost:8080/health`

## Pruebas de balanceo de carga

Ejemplo con `curl` en Linux o PowerShell:

```bash
curl "http://localhost:8080/temperature?ciudad=Tegucigalpa"
curl "http://localhost:8080/temperature?ciudad=San%20Pedro%20Sula"
curl "http://localhost:8080/temperature?ciudad=Tegucigalpa"
```

Repite varias veces y observe los valores de `instancia` en las respuestas:

- API-1
- API-2
- API-3

### Prueba de caída de API

Para simular la caída de una instancia y verificar continuidad:

```bash
docker compose stop api2
curl "http://localhost:8080/temperature?ciudad=Tegucigalpa"
```

Nginx seguirá distribuyendo tráfico entre las instancias activas.

## Uso del notebook

Abre `http://localhost:8888` en el navegador.

El archivo principal es `notebook/analisis.ipynb`.

### Qué analiza el notebook

- Lecturas ordenadas por fecha y hora
- Gráfico de temperatura de Tegucigalpa
- Gráfico de temperatura de San Pedro Sula
- Gráfico comparativo Tegucigalpa vs San Pedro Sula
- Resumen estadístico con temperatura mínima, máxima y promedio

## Configuración de la base de datos

La base de datos MySQL se inicializa con:

- Base de datos: `clima`
- Usuario: `clima_user`
- Contraseña: `clima_pass`

La tabla `lecturas` incluye:

- `ciudad`
- `temperatura`
- `fecha_hora`
- `unidad`
- `latitud`
- `longitud`
- `instancia_api`

## Arquitectura

El flujo completo es:

1. Sensores simulados envían solicitudes a Nginx
2. Nginx distribuye la carga entre API-1, API-2 y API-3
3. Cada API consulta Open-Meteo y guarda la lectura en MySQL
4. Jupyter Notebook recibe datos desde MySQL para análisis y visualización

## Comandos útiles

Ver logs de Nginx:

```bash
docker logs -f clima_nginx
```

Ver logs del sensor:

```bash
docker logs -f clima_sensor
```

Detener el proyecto:

```bash
docker compose down
```

## Notas adicionales

- El cache en cada API evita llamadas innecesarias a Open-Meteo durante 30 segundos.
- El endpoint `/historial/{ciudad}` permite consultar todas las lecturas almacenadas.
- El notebook fue diseñado para ejecutarse directamente contra MySQL en la red Docker.
