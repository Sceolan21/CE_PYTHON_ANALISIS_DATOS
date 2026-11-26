"""Prueba desde consola de la API histórica de Open-Meteo."""

import requests


URL_HISTORICO = "https://archive-api.open-meteo.com/v1/archive"
VARIABLES_DIARIAS = (
    "temperature_2m_mean,"
    "temperature_2m_max,"
    "temperature_2m_min"
)


def consultar_temperaturas(latitud, longitud, fecha_inicio, fecha_fin):
    """Consulta las temperaturas diarias de unas coordenadas y fechas."""
    parametros = {
        "latitude": latitud,
        "longitude": longitud,
        "start_date": fecha_inicio,
        "end_date": fecha_fin,
        "daily": VARIABLES_DIARIAS,
        "timezone": "Europe/Madrid",
    }

    respuesta = requests.get(
        URL_HISTORICO,
        params=parametros,
        timeout=30,
    )
    respuesta.raise_for_status()
    return respuesta.json()


def extraer_series(datos):
    """Extrae las cuatro listas diarias y comprueba sus longitudes."""
    diarios = datos["daily"]
    fechas = diarios["time"]
    medias = diarios["temperature_2m_mean"]
    maximas = diarios["temperature_2m_max"]
    minimas = diarios["temperature_2m_min"]

    longitudes = {
        len(fechas),
        len(medias),
        len(maximas),
        len(minimas),
    }
    if len(longitudes) != 1:
        raise ValueError("Las listas diarias no tienen la misma longitud.")

    return fechas, medias, maximas, minimas


def mostrar_temperaturas(datos):
    """Muestra los metadatos, unidades y temperaturas por fecha."""
    fechas, medias, maximas, minimas = extraer_series(datos)

    print("Coordenadas devueltas:", datos["latitude"], datos["longitude"])
    print("Zona horaria:", datos["timezone"])
    print("Unidades:", datos["daily_units"])
    print("Número de días:", len(fechas))
    print("\nFecha       Media   Máxima  Mínima")

    for fecha, media, maxima, minima in zip(
        fechas,
        medias,
        maximas,
        minimas,
    ):
        print(f"{fecha}  {media!s:>5}   {maxima!s:>6}  {minima!s:>6}")


def main():
    datos = consultar_temperaturas(
        latitud=37.76922,
        longitud=-3.79028,
        fecha_inicio="2025-01-01",
        fecha_fin="2025-01-07",
    )
    mostrar_temperaturas(datos)


if __name__ == "__main__":
    main()
