"""Funciones reutilizables para consultar las API de Open-Meteo."""

from datetime import date

import requests


URL_GEOCODIFICACION = "https://geocoding-api.open-meteo.com/v1/search"
URL_HISTORICO = "https://archive-api.open-meteo.com/v1/archive"
VARIABLES_DIARIAS = (
    "temperature_2m_mean,"
    "temperature_2m_max,"
    "temperature_2m_min"
)


def buscar_municipios(nombre, limite=10):
    """Busca municipios españoles y devuelve una lista normalizada."""
    nombre = nombre.strip()
    if not nombre:
        raise ValueError("Debes escribir el nombre de un municipio.")
    if not 1 <= limite <= 100:
        raise ValueError("El límite de resultados debe estar entre 1 y 100.")

    parametros = {
        "name": nombre,
        "count": limite,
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

    if not isinstance(datos, dict):
        raise ValueError("La API de geolocalización no devolvió un objeto JSON.")

    resultados = datos.get("results", [])
    if not isinstance(resultados, list):
        raise ValueError("La lista de municipios recibida no es válida.")

    municipios = []
    for lugar in resultados:
        try:
            municipio = {
                "id": lugar.get("id"),
                "nombre": lugar["name"],
                "region": lugar.get("admin1", ""),
                "pais": lugar.get("country", ""),
                "codigo_pais": lugar.get("country_code", ""),
                "latitud": lugar["latitude"],
                "longitud": lugar["longitude"],
                "zona_horaria": lugar.get("timezone", "Europe/Madrid"),
            }
        except (AttributeError, KeyError, TypeError) as error:
            raise ValueError(
                "Uno de los municipios recibidos no contiene los datos esperados."
            ) from error
        municipios.append(municipio)

    return municipios


def obtener_temperaturas(
    latitud,
    longitud,
    fecha_inicio,
    fecha_fin,
    zona_horaria="Europe/Madrid",
):
    """Devuelve registros diarios normalizados para un lugar y periodo."""
    _validar_periodo(fecha_inicio, fecha_fin)

    parametros = {
        "latitude": latitud,
        "longitude": longitud,
        "start_date": fecha_inicio,
        "end_date": fecha_fin,
        "daily": VARIABLES_DIARIAS,
        "timezone": zona_horaria,
    }
    respuesta = requests.get(
        URL_HISTORICO,
        params=parametros,
        timeout=30,
    )
    respuesta.raise_for_status()
    datos = respuesta.json()

    fechas, medias, maximas, minimas = _extraer_series_diarias(datos)

    return [
        {
            "fecha": fecha,
            "media": media,
            "maxima": maxima,
            "minima": minima,
        }
        for fecha, media, maxima, minima in zip(
            fechas,
            medias,
            maximas,
            minimas,
        )
    ]


def _validar_periodo(fecha_inicio, fecha_fin):
    """Comprueba el formato ISO de las fechas y su orden cronológico."""
    try:
        inicio = date.fromisoformat(fecha_inicio)
        fin = date.fromisoformat(fecha_fin)
    except (TypeError, ValueError) as error:
        raise ValueError("Las fechas deben utilizar el formato AAAA-MM-DD.") from error

    if inicio > fin:
        raise ValueError("La fecha inicial no puede ser posterior a la final.")


def _extraer_series_diarias(datos):
    """Valida la respuesta meteorológica y extrae sus listas diarias."""
    if not isinstance(datos, dict) or not isinstance(datos.get("daily"), dict):
        raise ValueError("La respuesta no contiene datos meteorológicos diarios.")

    diarios = datos["daily"]
    claves = [
        "time",
        "temperature_2m_mean",
        "temperature_2m_max",
        "temperature_2m_min",
    ]
    claves_ausentes = [clave for clave in claves if clave not in diarios]
    if claves_ausentes:
        raise ValueError(
            "Faltan series meteorológicas: " + ", ".join(claves_ausentes)
        )

    series = [diarios[clave] for clave in claves]
    if any(not isinstance(serie, list) for serie in series):
        raise ValueError("Las series meteorológicas deben ser listas.")
    if len({len(serie) for serie in series}) != 1:
        raise ValueError("Las series meteorológicas no tienen la misma longitud.")

    return tuple(series)

