"""Prueba desde consola de la API de geolocalización de Open-Meteo."""

import sys

from open_meteo import buscar_municipios


def mostrar_resultados(nombre, resultados):
    """Muestra de forma legible las localidades encontradas."""
    print(f"\nBúsqueda: {nombre}")
    print(f"Resultados encontrados: {len(resultados)}")

    if not resultados:
        print("No se ha encontrado ningún municipio.")
        return

    for indice, lugar in enumerate(resultados, start=1):
        print(
            f"{indice}. {lugar['nombre']} | "
            f"{lugar['region'] or 'Sin región'} | "
            f"{lugar['pais'] or 'Sin país'} | "
            f"latitud={lugar['latitud']} | "
            f"longitud={lugar['longitud']}"
        )


def main():
    municipios = sys.argv[1:] or ["Jaén"]

    for municipio in municipios:
        resultados = buscar_municipios(municipio)
        mostrar_resultados(municipio, resultados)


if __name__ == "__main__":
    main()
