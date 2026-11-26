"""Prueba desde consola de la API de geolocalización de Open-Meteo."""

import sys

import requests


URL_GEOCODIFICACION = "https://geocoding-api.open-meteo.com/v1/search"


def consultar_municipio(nombre):
    """Consulta un municipio español y devuelve los resultados de la API."""
    parametros = {
        "name": nombre,
        "count": 10,
        "language": "es",
        "format": "json",
        "countryCode": "ES",
    }

    respuesta = requests.get(
        URL_GEOCODIFICACION,
        params=parametros,
        timeout=15,
    )
    respuesta.raise_for_status()
    datos = respuesta.json()
    return datos.get("results", [])


def mostrar_resultados(nombre, resultados):
    """Muestra de forma legible las localidades encontradas."""
    print(f"\nBúsqueda: {nombre}")
    print(f"Resultados encontrados: {len(resultados)}")

    if not resultados:
        print("No se ha encontrado ningún municipio.")
        return

    for indice, lugar in enumerate(resultados, start=1):
        print(
            f"{indice}. {lugar['name']} | "
            f"{lugar.get('admin1', 'Sin región')} | "
            f"{lugar.get('country', 'Sin país')} | "
            f"latitud={lugar['latitude']} | "
            f"longitud={lugar['longitude']}"
        )


def main():
    municipios = sys.argv[1:] or ["Jaén"]

    for municipio in municipios:
        resultados = consultar_municipio(municipio)
        mostrar_resultados(municipio, resultados)


if __name__ == "__main__":
    main()
