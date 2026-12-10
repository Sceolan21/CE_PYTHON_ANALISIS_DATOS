"""Pruebas de estadísticas, formato de fechas y exportación CSV."""

import csv
from datetime import date
from pathlib import Path
import sys
import tempfile
import unittest


DIRECTORIO_APLICACION = Path(__file__).resolve().parents[1]
if str(DIRECTORIO_APLICACION) not in sys.path:
    sys.path.insert(0, str(DIRECTORIO_APLICACION))

from analisis import (
    calcular_amplitud_termica,
    calcular_resumen,
    exportar_csv,
    formatear_fecha,
)


REGISTROS = [
    {"fecha": "2025-01-01", "media": 7.1, "maxima": 12.8, "minima": 2.4},
    {"fecha": "2025-01-02", "media": 9.1, "maxima": 15.8, "minima": 3.5},
]


class PruebasAnalisis(unittest.TestCase):
    """Comprueba los cálculos puros del módulo de análisis."""

    def test_formatea_fecha_iso_y_objeto_date(self):
        self.assertEqual(formatear_fecha("2025-01-07"), "07/01/2025")
        self.assertEqual(formatear_fecha(date(2025, 12, 3)), "03/12/2025")

    def test_rechaza_fecha_invalida(self):
        for valor in (None, "07/01/2025", "fecha"):
            with self.subTest(valor=valor):
                with self.assertRaisesRegex(ValueError, "AAAA-MM-DD"):
                    formatear_fecha(valor)

    def test_calcula_amplitud_o_conserva_ausente(self):
        self.assertEqual(calcular_amplitud_termica(REGISTROS[0]), 10.4)
        self.assertIsNone(
            calcular_amplitud_termica(
                {"fecha": "2025-01-01", "maxima": 12.8, "minima": None}
            )
        )

    def test_calcula_resumen_completo(self):
        resumen = calcular_resumen(REGISTROS)
        self.assertEqual(resumen["numero_dias"], 2)
        self.assertEqual(resumen["temperatura_media"], 8.1)
        self.assertEqual(resumen["maxima_absoluta"], 15.8)
        self.assertEqual(resumen["fecha_maxima"], "2025-01-02")
        self.assertEqual(resumen["minima_absoluta"], 2.4)
        self.assertEqual(resumen["fecha_minima"], "2025-01-01")
        self.assertEqual(resumen["amplitud_media"], 11.35)

    def test_resumen_ignora_solo_los_valores_ausentes(self):
        registros = [
            REGISTROS[0],
            {"fecha": "2025-01-02", "media": None, "maxima": 14.0, "minima": None},
        ]
        resumen = calcular_resumen(registros)
        self.assertEqual(resumen["numero_dias"], 2)
        self.assertEqual(resumen["dias_con_media"], 1)
        self.assertEqual(resumen["temperatura_media"], 7.1)
        self.assertEqual(resumen["maxima_absoluta"], 14.0)
        self.assertEqual(resumen["minima_absoluta"], 2.4)
        self.assertEqual(resumen["amplitud_media"], 10.4)

    def test_resumen_vacio(self):
        resumen = calcular_resumen([])
        self.assertEqual(resumen["numero_dias"], 0)
        for clave in (
            "temperatura_media",
            "maxima_absoluta",
            "fecha_maxima",
            "minima_absoluta",
            "fecha_minima",
            "amplitud_media",
        ):
            self.assertIsNone(resumen[clave])


class PruebasExportacion(unittest.TestCase):
    """Comprueba el contenido y la codificación de los CSV."""

    def test_exporta_bom_fecha_visible_y_ausentes_vacios(self):
        registros = [
            REGISTROS[0],
            {"fecha": "2025-01-02", "media": None, "maxima": 12.9, "minima": None},
        ]
        with tempfile.TemporaryDirectory() as directorio:
            ruta = exportar_csv(registros, Path(directorio) / "datos.csv")
            self.assertTrue(ruta.read_bytes().startswith(b"\xef\xbb\xbf"))
            with ruta.open(encoding="utf-8-sig", newline="") as archivo:
                filas = list(csv.DictReader(archivo))

        self.assertEqual(filas[0]["fecha"], "01/01/2025")
        self.assertEqual(filas[0]["amplitud_termica"], "10.4")
        self.assertEqual(filas[1]["temperatura_media"], "")
        self.assertEqual(filas[1]["temperatura_minima"], "")
        self.assertEqual(filas[1]["amplitud_termica"], "")

    def test_rechaza_exportacion_sin_registros(self):
        with tempfile.TemporaryDirectory() as directorio:
            with self.assertRaisesRegex(ValueError, "No hay resultados"):
                exportar_csv([], Path(directorio) / "datos.csv")


if __name__ == "__main__":
    unittest.main()
