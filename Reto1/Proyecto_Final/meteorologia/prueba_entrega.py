"""Ejecuta tres consultas reales utilizadas como evidencia de la entrega."""

from analisis import calcular_resumen, formatear_fecha
from open_meteo import buscar_municipios, obtener_temperaturas


CASOS = (
    ("Jaén", "2025-01-01", "2025-01-07"),
    ("Cazorla", "2025-07-01", "2025-07-07"),
    ("Santiago de Compostela", "2025-10-01", "2025-10-07"),
)


def seleccionar_localidad(resultados, nombre):
    """Elige por nombre exacto sin asumir que el primer resultado es correcto."""
    for localidad in resultados:
        if localidad["nombre"].casefold() == nombre.casefold():
            return localidad
    raise ValueError(f'No se encontró una coincidencia exacta para "{nombre}".')


def ejecutar_pruebas():
    """Consulta los tres casos y devuelve sus resúmenes."""
    resultados = []
    for nombre, fecha_inicio, fecha_fin in CASOS:
        localidad = seleccionar_localidad(buscar_municipios(nombre), nombre)
        registros = obtener_temperaturas(
            localidad["latitud"],
            localidad["longitud"],
            fecha_inicio,
            fecha_fin,
            localidad["zona_horaria"],
        )
        resultados.append((localidad, fecha_inicio, fecha_fin, calcular_resumen(registros)))
    return resultados


def main():
    """Muestra una evidencia breve y legible de cada consulta."""
    for numero, (localidad, inicio, fin, resumen) in enumerate(ejecutar_pruebas(), 1):
        print(f"Prueba {numero}: {localidad['nombre']} ({localidad['region']})")
        print(f"Periodo: {formatear_fecha(inicio)} - {formatear_fecha(fin)}")
        print(f"Días recibidos: {resumen['numero_dias']}")
        print(f"Temperatura media: {resumen['temperatura_media']} °C")
        print(f"Máxima absoluta: {resumen['maxima_absoluta']} °C")
        print(f"Mínima absoluta: {resumen['minima_absoluta']} °C")
        print()


if __name__ == "__main__":
    main()
