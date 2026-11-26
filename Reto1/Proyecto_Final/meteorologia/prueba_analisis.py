"""Prueba de integración del análisis y la exportación CSV."""

from pathlib import Path

from analisis import calcular_resumen, exportar_csv
from open_meteo import obtener_temperaturas


DIRECTORIO_RESULTADOS = Path(__file__).resolve().parent / "resultados"


def main():
    registros = obtener_temperaturas(
        latitud=37.76922,
        longitud=-3.79028,
        fecha_inicio="2025-01-01",
        fecha_fin="2025-01-07",
    )

    resumen = calcular_resumen(registros)
    print("Resumen estadístico:")
    for nombre, valor in resumen.items():
        print(f"- {nombre}: {valor}")

    ruta = DIRECTORIO_RESULTADOS / "temperaturas_jaen_2025-01-01_2025-01-07.csv"
    ruta = exportar_csv(registros, ruta)
    print("CSV guardado en:", ruta)


if __name__ == "__main__":
    main()
