"""Pruebas de componentes de presentación, hilos, errores y logging."""

from logging.handlers import RotatingFileHandler
from pathlib import Path
from queue import Queue
import sys
import unittest
from unittest.mock import Mock

from requests import ConnectionError, HTTPError, RequestException, Timeout


DIRECTORIO_APLICACION = Path(__file__).resolve().parents[1]
if str(DIRECTORIO_APLICACION) not in sys.path:
    sys.path.insert(0, str(DIRECTORIO_APLICACION))

from main import (
    LOGGER,
    AplicacionMeteorologica,
    configurar_logging,
    crear_figura_temperaturas,
)


REGISTROS = [
    {"fecha": "2025-01-01", "media": 7.1, "maxima": 12.8, "minima": 2.4},
    {"fecha": "2025-01-02", "media": None, "maxima": 12.9, "minima": None},
]


class PruebasPresentacion(unittest.TestCase):
    """Comprueba funciones de presentación que no requieren abrir Tkinter."""

    def test_figura_contiene_las_tres_series(self):
        figura = crear_figura_temperaturas(REGISTROS, "Jaén")
        ejes = figura.axes[0]
        self.assertEqual(
            [linea.get_label() for linea in ejes.lines],
            ["Máxima", "Media", "Mínima"],
        )
        self.assertEqual(ejes.xaxis.get_major_formatter().fmt, "%d/%m/%Y")
        self.assertEqual(ejes.get_title(), "Evolución de las temperaturas — Jaén")
        self.assertEqual(ejes.lines[1].get_ydata().tolist(), [7.1, None])

    def test_figura_rechaza_lista_vacia(self):
        with self.assertRaisesRegex(ValueError, "No hay resultados"):
            crear_figura_temperaturas([], "Jaén")

    def test_formateadores_visibles(self):
        clase = AplicacionMeteorologica
        self.assertEqual(clase._formatear_fecha("2025-01-02"), "02/01/2025")
        self.assertEqual(clase._formatear_temperatura(7.14), "7.1")
        self.assertEqual(clase._formatear_temperatura(None), "—")
        self.assertEqual(clase._formatear_medida(9.14), "9.14 °C")
        self.assertEqual(clase._formatear_medida(None), "—")
        self.assertEqual(
            clase._formatear_extremo(15.8, "2025-01-05"),
            "15.8 °C\n05/01/2025",
        )

    def test_describe_localidad_sin_separadores_sobrantes(self):
        self.assertEqual(
            AplicacionMeteorologica._describir_localidad(
                {"nombre": "Jaén", "region": "Andalucía", "pais": "España"}
            ),
            "Jaén — Andalucía — España",
        )
        self.assertEqual(
            AplicacionMeteorologica._describir_localidad(
                {"nombre": "Jaén", "region": "", "pais": "España"}
            ),
            "Jaén — España",
        )

    def test_nombre_de_exportacion(self):
        objeto = Mock()
        objeto.registros = REGISTROS
        objeto.localidad_consultada = {"nombre": "Jaén"}
        nombre = AplicacionMeteorologica._crear_nombre_exportacion(objeto)
        self.assertEqual(
            nombre,
            "temperaturas_jaén_01-01-2025_02-01-2025.csv",
        )


class PruebasErrores(unittest.TestCase):
    """Comprueba la traducción de excepciones a mensajes para el usuario."""

    def test_mensajes_de_errores_conocidos(self):
        casos = (
            (Timeout(), "consulta", "tardó demasiado"),
            (ConnectionError(), "busqueda", "conectar con Open-Meteo"),
            (ValueError("Periodo incorrecto"), "consulta", "Periodo incorrecto"),
            (RequestException(), "consulta", "comunicación con Open-Meteo"),
            (RuntimeError(), "consulta", "error inesperado"),
        )
        for error, operacion, esperado in casos:
            with self.subTest(error=type(error).__name__):
                mensaje = AplicacionMeteorologica._mensaje_error(error, operacion)
                self.assertIn(esperado, mensaje)

    def test_mensaje_http_incluye_codigo(self):
        respuesta = Mock(status_code=503)
        error = HTTPError(response=respuesta)
        mensaje = AplicacionMeteorologica._mensaje_error(error, "consulta")
        self.assertIn("HTTP 503", mensaje)


class PruebasTrabajador(unittest.TestCase):
    """Comprueba la comunicación del trabajador mediante Queue."""

    def setUp(self):
        self.objeto = Mock()
        self.objeto.cola_resultados = Queue()

    def test_deposita_resultado_y_contexto(self):
        AplicacionMeteorologica._trabajador(
            self.objeto,
            "doblar",
            lambda valor: valor * 2,
            (3,),
            {"origen": "prueba"},
        )
        mensaje = self.objeto.cola_resultados.get_nowait()
        self.assertEqual(
            mensaje,
            ("resultado", "doblar", 6, {"origen": "prueba"}),
        )

    def test_deposita_error_controlado(self):
        def fallar():
            raise ValueError("dato incorrecto")

        AplicacionMeteorologica._trabajador(
            self.objeto,
            "prueba",
            fallar,
            (),
            {},
        )
        mensaje = self.objeto.cola_resultados.get_nowait()
        self.assertEqual(mensaje[0:2], ("error", "prueba"))
        self.assertIsInstance(mensaje[2], ValueError)


class PruebasLogging(unittest.TestCase):
    """Comprueba los límites configurados para la rotación del log."""

    def test_configuracion_es_idempotente_y_usa_limites_previstos(self):
        configurar_logging()
        configurar_logging()
        manejadores = [
            manejador
            for manejador in LOGGER.handlers
            if isinstance(manejador, RotatingFileHandler)
        ]
        self.assertEqual(len(manejadores), 1)
        self.assertEqual(manejadores[0].maxBytes, 3_000_000)
        self.assertEqual(manejadores[0].backupCount, 10)
        self.assertEqual(Path(manejadores[0].baseFilename).parent.name, "logs")


if __name__ == "__main__":
    unittest.main()
