"""Prueba desde consola de las funciones meteorológicas reutilizables."""


from open_meteo import obtener_temperaturas


def mostrar_temperaturas(registros):
    """Muestra los registros normalizados devueltos por open_meteo.py."""
    print("Número de días:", len(registros))
    print("\nFecha       Media   Máxima  Mínima")

    for registro in registros:
        print(
            f"{registro['fecha']}  "
            f"{registro['media']!s:>5}   "
            f"{registro['maxima']!s:>6}  "
            f"{registro['minima']!s:>6}"
        )


def main():
    registros = obtener_temperaturas(
        latitud=37.76922,
        longitud=-3.79028,
        fecha_inicio="2025-01-01",
        fecha_fin="2025-01-07",
    )
    mostrar_temperaturas(registros)


if __name__ == "__main__":
    main()
