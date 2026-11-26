"""Interfaz gráfica de la aplicación meteorológica."""

from datetime import date
import tkinter as tk
from tkinter import ttk

from requests import RequestException
from tkcalendar import DateEntry

from analisis import formatear_fecha
from open_meteo import buscar_municipios, obtener_temperaturas


class AplicacionMeteorologica(tk.Tk):
    """Ventana principal de la aplicación."""

    def __init__(self):
        super().__init__()
        self.title("Consulta meteorológica histórica")
        self.geometry("980x700")
        self.minsize(820, 600)

        self.municipio = tk.StringVar()
        self.estado = tk.StringVar(value="Aplicación preparada.")
        self.localidades = []
        self.registros = []

        self._configurar_estilos()
        self._crear_interfaz()

    def _configurar_estilos(self):
        """Define los estilos comunes de la ventana."""
        estilo = ttk.Style(self)
        estilo.configure("Titulo.TLabel", font=("Segoe UI", 18, "bold"))
        estilo.configure("Subtitulo.TLabel", foreground="#555555")
        estilo.configure("Estado.TLabel", padding=(10, 6))

    def _crear_interfaz(self):
        """Crea y distribuye todos los controles de la aplicación."""
        contenedor = ttk.Frame(self, padding=16)
        contenedor.grid(row=0, column=0, sticky="nsew")

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)
        contenedor.rowconfigure(4, weight=1)

        ttk.Label(
            contenedor,
            text="Consulta meteorológica histórica",
            style="Titulo.TLabel",
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            contenedor,
            text="Busca un municipio y consulta sus temperaturas por fechas.",
            style="Subtitulo.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(0, 14))

        self._crear_buscador(contenedor)
        self._crear_selector_fechas(contenedor)
        self._crear_tabla(contenedor)

        ttk.Label(
            contenedor,
            textvariable=self.estado,
            style="Estado.TLabel",
            relief="sunken",
            anchor="w",
        ).grid(row=5, column=0, sticky="ew", pady=(12, 0))

    def _crear_buscador(self, contenedor):
        """Crea el campo de municipio y la lista de coincidencias."""
        marco = ttk.LabelFrame(contenedor, text="1. Selección de localidad", padding=12)
        marco.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        marco.columnconfigure(1, weight=1)

        ttk.Label(marco, text="Municipio:").grid(
            row=0, column=0, sticky="w", padx=(0, 8)
        )
        self.entrada_municipio = ttk.Entry(
            marco,
            textvariable=self.municipio,
        )
        self.entrada_municipio.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.entrada_municipio.bind("<Return>", self._buscar_localidad)

        self.boton_buscar = ttk.Button(
            marco,
            text="Buscar",
            command=self._buscar_localidad,
        )
        self.boton_buscar.grid(row=0, column=2)

        ttk.Label(marco, text="Localidades encontradas:").grid(
            row=1, column=0, columnspan=3, sticky="w", pady=(10, 4)
        )

        marco_lista = ttk.Frame(marco)
        marco_lista.grid(row=2, column=0, columnspan=3, sticky="ew")
        marco_lista.columnconfigure(0, weight=1)

        self.lista_localidades = tk.Listbox(
            marco_lista,
            height=4,
            exportselection=False,
            activestyle="none",
        )
        self.lista_localidades.grid(row=0, column=0, sticky="ew")
        desplazamiento = ttk.Scrollbar(
            marco_lista,
            orient="vertical",
            command=self.lista_localidades.yview,
        )
        desplazamiento.grid(row=0, column=1, sticky="ns")
        self.lista_localidades.configure(yscrollcommand=desplazamiento.set)
        self.lista_localidades.bind(
            "<<ListboxSelect>>",
            self._actualizar_localidad_seleccionada,
        )

    def _crear_selector_fechas(self, contenedor):
        """Crea los calendarios y el botón de consulta."""
        marco = ttk.LabelFrame(contenedor, text="2. Periodo de consulta", padding=12)
        marco.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        marco.columnconfigure(5, weight=1)

        ttk.Label(marco, text="Desde:").grid(row=0, column=0, padx=(0, 6))
        self.fecha_inicio = DateEntry(
            marco,
            date_pattern="dd/mm/yyyy",
            maxdate=date.today(),
            width=12,
        )
        self.fecha_inicio.grid(row=0, column=1, padx=(0, 18))

        ttk.Label(marco, text="Hasta:").grid(row=0, column=2, padx=(0, 6))
        self.fecha_fin = DateEntry(
            marco,
            date_pattern="dd/mm/yyyy",
            maxdate=date.today(),
            width=12,
        )
        self.fecha_fin.grid(row=0, column=3, padx=(0, 18))

        self.boton_consultar = ttk.Button(
            marco,
            text="Consultar temperaturas",
            command=self._consultar_temperaturas,
        )
        self.boton_consultar.grid(row=0, column=4)

    def _crear_tabla(self, contenedor):
        """Crea la tabla que mostrará los resultados diarios."""
        marco = ttk.LabelFrame(contenedor, text="3. Resultados", padding=12)
        marco.grid(row=4, column=0, sticky="nsew")
        marco.columnconfigure(0, weight=1)
        marco.rowconfigure(0, weight=1)

        columnas = ("fecha", "media", "maxima", "minima")
        self.tabla_resultados = ttk.Treeview(
            marco,
            columns=columnas,
            show="headings",
            height=10,
        )
        encabezados = {
            "fecha": "Fecha",
            "media": "Media (°C)",
            "maxima": "Máxima (°C)",
            "minima": "Mínima (°C)",
        }
        for columna, encabezado in encabezados.items():
            self.tabla_resultados.heading(columna, text=encabezado)
            self.tabla_resultados.column(columna, anchor="center", width=140)

        self.tabla_resultados.grid(row=0, column=0, sticky="nsew")
        desplazamiento = ttk.Scrollbar(
            marco,
            orient="vertical",
            command=self.tabla_resultados.yview,
        )
        desplazamiento.grid(row=0, column=1, sticky="ns")
        self.tabla_resultados.configure(yscrollcommand=desplazamiento.set)

    def _buscar_localidad(self, _evento=None):
        """Busca localidades y muestra las coincidencias recibidas."""
        nombre = self.municipio.get().strip()
        if not nombre:
            self.estado.set("Escribe un municipio antes de buscar.")
            self.entrada_municipio.focus_set()
            return

        self._vaciar_localidades()
        self._vaciar_tabla()
        self.registros = []
        self.estado.set(f'Buscando localidades para "{nombre}"...')
        self.boton_buscar.state(["disabled"])
        self.update_idletasks()

        try:
            self.localidades = buscar_municipios(nombre)
        except (ValueError, RequestException) as error:
            self.estado.set(f"No se pudo completar la búsqueda: {error}")
            return
        finally:
            self.boton_buscar.state(["!disabled"])

        if not self.localidades:
            self.estado.set(f'No se encontraron localidades para "{nombre}".')
            return

        for localidad in self.localidades:
            self.lista_localidades.insert(
                tk.END,
                self._describir_localidad(localidad),
            )

        self.lista_localidades.selection_set(0)
        self.lista_localidades.activate(0)
        self._actualizar_localidad_seleccionada()

    def _consultar_temperaturas(self):
        """Consulta las temperaturas y carga los registros en la tabla."""
        localidad = self._obtener_localidad_seleccionada()
        if localidad is None:
            self.estado.set("Selecciona una localidad antes de consultar.")
            return

        fecha_inicio = self.fecha_inicio.get_date()
        fecha_fin = self.fecha_fin.get_date()
        if fecha_inicio > fecha_fin:
            self.estado.set("La fecha inicial no puede ser posterior a la final.")
            return

        self._vaciar_tabla()
        self.registros = []
        self.estado.set(
            f"Consultando temperaturas de {localidad['nombre']}..."
        )
        self.boton_consultar.state(["disabled"])
        self.update_idletasks()

        try:
            self.registros = obtener_temperaturas(
                localidad["latitud"],
                localidad["longitud"],
                fecha_inicio.isoformat(),
                fecha_fin.isoformat(),
                localidad.get("zona_horaria") or "Europe/Madrid",
            )
        except (ValueError, RequestException) as error:
            self.estado.set(f"No se pudo completar la consulta: {error}")
            return
        finally:
            self.boton_consultar.state(["!disabled"])

        if not self.registros:
            self.estado.set("La consulta no devolvió datos para el periodo elegido.")
            return

        for registro in self.registros:
            self.tabla_resultados.insert(
                "",
                tk.END,
                values=(
                    self._formatear_fecha(registro["fecha"]),
                    self._formatear_temperatura(registro.get("media")),
                    self._formatear_temperatura(registro.get("maxima")),
                    self._formatear_temperatura(registro.get("minima")),
                ),
            )

        self.estado.set(
            f"Consulta completada: {len(self.registros)} días de "
            f"{localidad['nombre']}."
        )

    def _actualizar_localidad_seleccionada(self, _evento=None):
        """Muestra en la barra de estado la localidad elegida."""
        localidad = self._obtener_localidad_seleccionada()
        if localidad is not None:
            self._vaciar_tabla()
            self.registros = []
            self.estado.set(
                f"Localidad seleccionada: {self._describir_localidad(localidad)}."
            )

    def _obtener_localidad_seleccionada(self):
        """Devuelve la localidad vinculada a la fila seleccionada."""
        seleccion = self.lista_localidades.curselection()
        if not seleccion:
            return None

        indice = seleccion[0]
        if indice >= len(self.localidades):
            return None
        return self.localidades[indice]

    def _vaciar_localidades(self):
        """Elimina coincidencias anteriores y su correspondencia interna."""
        self.localidades = []
        self.lista_localidades.delete(0, tk.END)

    def _vaciar_tabla(self):
        """Elimina todos los registros visibles de la tabla."""
        elementos = self.tabla_resultados.get_children()
        if elementos:
            self.tabla_resultados.delete(*elementos)

    @staticmethod
    def _describir_localidad(localidad):
        """Construye un texto legible para una localidad normalizada."""
        partes = [
            localidad.get("nombre"),
            localidad.get("region"),
            localidad.get("pais"),
        ]
        return " — ".join(parte for parte in partes if parte)

    @staticmethod
    def _formatear_fecha(valor):
        """Convierte una fecha interna ISO al formato visible DD/MM/AAAA."""
        return formatear_fecha(valor)

    @staticmethod
    def _formatear_temperatura(valor):
        """Prepara una temperatura para la tabla conservando los ausentes."""
        return "—" if valor is None else f"{valor:.1f}"


def main():
    """Inicia la aplicación de escritorio."""
    aplicacion = AplicacionMeteorologica()
    aplicacion.mainloop()


if __name__ == "__main__":
    main()

