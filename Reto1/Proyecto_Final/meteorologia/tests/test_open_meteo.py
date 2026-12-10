"""Pruebas de las funciones de acceso y normalización de Open-Meteo."""

from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch


DIRECTORIO_APLICACION = Path(__file__).resolve().parents[1]
if str(DIRECTORIO_APLICACION) not in sys.path:
    sys.path.insert(0, str(DIRECTORIO_APLICACION))

import open_meteo


class PruebasBuscarMunicipios(unittest.TestCase):
    """Comprueba la búsqueda y normalización de localidades."""

    def test_normaliza_resultado_y_parametros(self):
        respuesta = Mock()
        respuesta.json.return_value = {
            "results": [
                {
                    "id": 2516395,
                    "name": "Jaén",
                    "admin1": "Andalucía",
                    "country": "España",
                    "country_code": "ES",
                    "latitude": 37.76922,
                    "longitude": -3.79028,
                    "timezone": "Europe/Madrid",
                }
            ]
        }

        with patch("open_meteo.requests.get", return_value=respuesta) as peticion:
            municipios = open_meteo.buscar_municipios("  Jaén  ", limite=5)

        respuesta.raise_for_status.assert_called_once_with()
        peticion.assert_called_once_with(
            open_meteo.URL_GEOCODIFICACION,
            params={
                "name": "Jaén",
                "count": 5,
                "language": "es",
                "format": "json",
                "countryCode": "ES",
            },
            timeout=15,
        )
        self.assertEqual(municipios[0]["nombre"], "Jaén")
        self.assertEqual(municipios[0]["region"], "Andalucía")
        self.assertEqual(municipios[0]["latitud"], 37.76922)
        self.assertEqual(municipios[0]["zona_horaria"], "Europe/Madrid")

    def test_devuelve_lista_vacia_si_no_hay_resultados(self):
        respuesta = Mock()
        respuesta.json.return_value = {}
        with patch("open_meteo.requests.get", return_value=respuesta):
            self.assertEqual(open_meteo.buscar_municipios("Municipio inventado"), [])

    def test_rechaza_nombre_vacio(self):
        with self.assertRaisesRegex(ValueError, "nombre de un municipio"):
            open_meteo.buscar_municipios("   ")

    def test_rechaza_limites_fuera_de_rango(self):
        for limite in (0, 101):
            with self.subTest(limite=limite):
                with self.assertRaisesRegex(ValueError, "entre 1 y 100"):
                    open_meteo.buscar_municipios("Jaén", limite)

    def test_rechaza_estructura_invalida(self):
        for datos in ([], {"results": {}}, {"results": [{"name": "Jaén"}]}):
            with self.subTest(datos=datos):
                respuesta = Mock()
                respuesta.json.return_value = datos
                with patch("open_meteo.requests.get", return_value=respuesta):
                    with self.assertRaises(ValueError):
                        open_meteo.buscar_municipios("Jaén")


class PruebasObtenerTemperaturas(unittest.TestCase):
    """Comprueba la consulta y normalización de datos diarios."""

    def test_crea_registros_paralelos_y_parametros(self):
        respuesta = Mock()
        respuesta.json.return_value = {
            "daily": {
                "time": ["2025-01-01", "2025-01-02"],
                "temperature_2m_mean": [7.1, 7.3],
                "temperature_2m_max": [12.8, 12.9],
                "temperature_2m_min": [2.4, 2.5],
            }
        }

        with patch("open_meteo.requests.get", return_value=respuesta) as peticion:
            registros = open_meteo.obtener_temperaturas(
                37.76922,
                -3.79028,
                "2025-01-01",
                "2025-01-02",
            )

        respuesta.raise_for_status.assert_called_once_with()
        parametros = peticion.call_args.kwargs["params"]
        self.assertEqual(parametros["start_date"], "2025-01-01")
        self.assertEqual(parametros["end_date"], "2025-01-02")
        self.assertEqual(parametros["daily"], open_meteo.VARIABLES_DIARIAS)
        self.assertEqual(peticion.call_args.kwargs["timeout"], 30)
        self.assertEqual(
            registros[1],
            {
                "fecha": "2025-01-02",
                "media": 7.3,
                "maxima": 12.9,
                "minima": 2.5,
            },
        )

    def test_rechaza_formato_y_orden_de_fechas(self):
        casos = (
            ("01/01/2025", "2025-01-02", "formato"),
            ("2025-01-03", "2025-01-02", "posterior"),
        )
        for inicio, fin, mensaje in casos:
            with self.subTest(inicio=inicio, fin=fin):
                with self.assertRaisesRegex(ValueError, mensaje):
                    open_meteo.obtener_temperaturas(1, 2, inicio, fin)

    def test_rechaza_series_ausentes_o_desiguales(self):
        casos = (
            {},
            {"daily": {"time": []}},
            {
                "daily": {
                    "time": ["2025-01-01"],
                    "temperature_2m_mean": [7.1, 7.2],
                    "temperature_2m_max": [12.8],
                    "temperature_2m_min": [2.4],
                }
            },
        )
        for datos in casos:
            with self.subTest(datos=datos):
                respuesta = Mock()
                respuesta.json.return_value = datos
                with patch("open_meteo.requests.get", return_value=respuesta):
                    with self.assertRaises(ValueError):
                        open_meteo.obtener_temperaturas(
                            1,
                            2,
                            "2025-01-01",
                            "2025-01-02",
                        )


if __name__ == "__main__":
    unittest.main()
