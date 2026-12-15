"""Genera la gráfica y la captura utilizadas como evidencias de entrega."""

import csv
from datetime import date, datetime
from pathlib import Path

from PIL import ImageGrab

from main import AplicacionMeteorologica, crear_figura_temperaturas


DIRECTORIO = Path(__file__).resolve().parent
RUTA_CSV = DIRECTORIO / "resultados" / "temperaturas_jaen_2025-01-01_2025-01-07.csv"
DIRECTORIO_EVIDENCIAS = DIRECTORIO / "evidencias"


def leer_registros():
    """Reconstruye registros normalizados desde el CSV de ejemplo."""
    with RUTA_CSV.open(encoding="utf-8-sig", newline="") as archivo:
        filas = csv.DictReader(archivo)
        return [
            {
                "fecha": datetime.strptime(fila["fecha"], "%d/%m/%Y")
                .date()
                .isoformat(),
                "media": float(fila["temperatura_media"]),
                "maxima": float(fila["temperatura_maxima"]),
                "minima": float(fila["temperatura_minima"]),
            }
            for fila in filas
        ]


def generar_grafica(registros):
    """Guarda la gráfica de las tres temperaturas en formato PNG."""
    figura = crear_figura_temperaturas(registros, "Jaén")
    ruta = DIRECTORIO_EVIDENCIAS / "grafica_temperaturas_jaen.png"
    figura.savefig(ruta, dpi=140, bbox_inches="tight")
    return ruta


def generar_captura(registros):
    """Carga datos de ejemplo en la interfaz y captura su ventana."""
    localidad = {
        "nombre": "Jaén",
        "region": "Andalucía",
        "pais": "España",
        "latitud": 37.76922,
        "longitud": -3.79028,
        "zona_horaria": "Europe/Madrid",
    }
    aplicacion = AplicacionMeteorologica()
    aplicacion.localidades = [localidad]
    aplicacion.lista_localidades.insert(
        "end",
        aplicacion._describir_localidad(localidad),
    )
    aplicacion.lista_localidades.selection_set(0)
    aplicacion._actualizar_localidad_seleccionada()
    aplicacion.fecha_inicio.set_date(date.fromisoformat(registros[0]["fecha"]))
    aplicacion.fecha_fin.set_date(date.fromisoformat(registros[-1]["fecha"]))
    aplicacion._completar_consulta(
        registros,
        {
            "localidad": localidad,
            "fecha_inicio": registros[0]["fecha"],
            "fecha_fin": registros[-1]["fecha"],
        },
    )
    aplicacion.attributes("-topmost", True)
    aplicacion.update_idletasks()
    aplicacion.update()

    izquierda = aplicacion.winfo_rootx()
    superior = aplicacion.winfo_rooty()
    derecha = izquierda + aplicacion.winfo_width()
    inferior = superior + aplicacion.winfo_height()
    ruta = DIRECTORIO_EVIDENCIAS / "interfaz_funcionando.png"
    ImageGrab.grab(bbox=(izquierda, superior, derecha, inferior)).save(ruta)
    aplicacion.destroy()
    return ruta


def main():
    """Genera ambas evidencias y muestra sus rutas."""
    DIRECTORIO_EVIDENCIAS.mkdir(parents=True, exist_ok=True)
    registros = leer_registros()
    print("Gráfica:", generar_grafica(registros))
    print("Interfaz:", generar_captura(registros))


if __name__ == "__main__":
    main()
