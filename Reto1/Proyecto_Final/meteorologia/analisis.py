"""Funciones de análisis y exportación de datos meteorológicos."""

import csv
from datetime import date
from pathlib import Path
from statistics import mean


COLUMNAS_CSV = [
    "fecha",
    "temperatura_media",
    "temperatura_maxima",
    "temperatura_minima",
    "amplitud_termica",
]


def formatear_fecha(fecha):
    """Convierte una fecha ISO al formato de presentación DD/MM/AAAA."""
    if isinstance(fecha, date):
        fecha_normalizada = fecha
    else:
        try:
            fecha_normalizada = date.fromisoformat(fecha)
        except (TypeError, ValueError) as error:
            raise ValueError("La fecha debe utilizar el formato AAAA-MM-DD.") from error

    return fecha_normalizada.strftime("%d/%m/%Y")


def calcular_amplitud_termica(registro):
    """Calcula la amplitud diaria o devuelve None si falta algún extremo."""
    maxima = registro.get("maxima")
    minima = registro.get("minima")
    if maxima is None or minima is None:
        return None
    return round(maxima - minima, 2)


def calcular_resumen(registros):
    """Calcula el resumen estadístico de una lista de registros diarios."""
    medias = [
        registro["media"]
        for registro in registros
        if registro.get("media") is not None
    ]
    registros_maximas = [
        registro
        for registro in registros
        if registro.get("maxima") is not None
    ]
    registros_minimas = [
        registro
        for registro in registros
        if registro.get("minima") is not None
    ]
    amplitudes = [
        amplitud
        for registro in registros
        if (amplitud := calcular_amplitud_termica(registro)) is not None
    ]

    registro_maxima = (
        max(registros_maximas, key=lambda registro: registro["maxima"])
        if registros_maximas
        else None
    )
    registro_minima = (
        min(registros_minimas, key=lambda registro: registro["minima"])
        if registros_minimas
        else None
    )

    return {
        "numero_dias": len(registros),
        "dias_con_media": len(medias),
        "temperatura_media": _media_redondeada(medias),
        "maxima_absoluta": (
            registro_maxima["maxima"] if registro_maxima else None
        ),
        "fecha_maxima": registro_maxima["fecha"] if registro_maxima else None,
        "minima_absoluta": (
            registro_minima["minima"] if registro_minima else None
        ),
        "fecha_minima": registro_minima["fecha"] if registro_minima else None,
        "amplitud_media": _media_redondeada(amplitudes),
    }


def exportar_csv(registros, ruta):
    """Guarda los registros en CSV y devuelve la ruta utilizada."""
    if not registros:
        raise ValueError("No hay resultados para exportar.")

    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    with ruta.open("w", encoding="utf-8-sig", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=COLUMNAS_CSV)
        escritor.writeheader()

        for registro in registros:
            escritor.writerow(
                {
                    "fecha": formatear_fecha(registro["fecha"]),
                    "temperatura_media": registro.get("media"),
                    "temperatura_maxima": registro.get("maxima"),
                    "temperatura_minima": registro.get("minima"),
                    "amplitud_termica": calcular_amplitud_termica(registro),
                }
            )

    return ruta


def _media_redondeada(valores):
    """Devuelve la media redondeada o None para una colección vacía."""
    return round(mean(valores), 2) if valores else None

