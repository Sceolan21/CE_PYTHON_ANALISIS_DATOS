"""Interfaz gráfica de la aplicación meteorológica."""

from datetime import date, datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

from matplotlib import dates as mdates
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from requests import RequestException
from tkcalendar import DateEntry

from analisis import calcular_resumen, exportar_csv, formatear_fecha
from open_meteo import buscar_municipios, obtener_temperaturas


def crear_figura_temperaturas(registros, nombre_localidad):
    """Crea la figura con las temperaturas máxima, media y mínima."""
    if not registros:
        raise ValueError("No hay resultados para representar.")

    fechas = [
        datetime.strptime(registro["fecha"], "%Y-%m-%d")
        for registro in registros
    ]
    figura = Figure(figsize=(9, 5), dpi=100)
    ejes = figura.add_subplot(111)
    series = (
        ("maxima", "Máxima", "#d62728"),
        ("media", "Media", "#ff7f0e"),
        ("minima", "Mínima", "#1f77b4"),
    )
    for clave, etiqueta, color in series:
        ejes.plot(
            fechas,
            [registro.get(clave) for registro in registros],
            marker="o",
            markersize=4,
            linewidth=1.8,
            label=etiqueta,
            color=color,
        )

    ejes.set_title(f"Evolución de las temperaturas — {nombre_localidad}")
    ejes.set_xlabel("Fecha")
    ejes.set_ylabel("Temperatura (°C)")
    ejes.xaxis.set_major_locator(mdates.AutoDateLocator())
    ejes.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m/%Y"))
    ejes.grid(True, alpha=0.3)
    ejes.legend()
    figura.autofmt_xdate()
    figura.tight_layout()
    return figura


class AplicacionMeteorologica(tk.Tk):
    """Ventana principal de la aplicación."""

    def __init__(self):
        super().__init__()
        self.title("Consulta meteorológica histórica")
        self.geometry("1000x780")
        self.minsize(860, 680)

        self.municipio = tk.StringVar()
        self.estado = tk.StringVar(value="Aplicación preparada.")
        self.localidades = []
        self.registros = []
        self.localidad_consultada = None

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
        """Crea la tabla, el resumen y las acciones sobre los resultados."""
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

        self._crear_resumen(marco)
        self._crear_acciones_resultados(marco)

    def _crear_resumen(self, marco_resultados):
        """Crea los indicadores estadísticos del periodo consultado."""
        marco = ttk.LabelFrame(
            marco_resultados,
            text="Resumen del periodo",
            padding=10,
        )
        marco.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        for columna in range(5):
            marco.columnconfigure(columna, weight=1)

        self.resumen_variables = {
            "numero_dias": tk.StringVar(value="—"),
            "temperatura_media": tk.StringVar(value="—"),
            "maxima_absoluta": tk.StringVar(value="—"),
            "minima_absoluta": tk.StringVar(value="—"),
            "amplitud_media": tk.StringVar(value="—"),
        }
        indicadores = (
            ("Días", "numero_dias"),
            ("Media", "temperatura_media"),
            ("Máxima absoluta", "maxima_absoluta"),
            ("Mínima absoluta", "minima_absoluta"),
            ("Amplitud media", "amplitud_media"),
        )
        for columna, (titulo, clave) in enumerate(indicadores):
            ttk.Label(marco, text=titulo).grid(
                row=0,
                column=columna,
                padx=8,
                sticky="n",
            )
            ttk.Label(
                marco,
                textvariable=self.resumen_variables[clave],
                font=("Segoe UI", 10, "bold"),
                justify="center",
            ).grid(row=1, column=columna, padx=8, pady=(3, 0), sticky="n")

    def _crear_acciones_resultados(self, marco_resultados):
        """Crea los botones para representar y exportar la consulta."""
        marco = ttk.Frame(marco_resultados)
        marco.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="e",
            pady=(10, 0),
        )
        self.boton_grafica = ttk.Button(
            marco,
            text="Mostrar gráfica",
            command=self._mostrar_grafica,
            state="disabled",
        )
        self.boton_grafica.grid(row=0, column=0, padx=(0, 8))
        self.boton_exportar = ttk.Button(
            marco,
            text="Exportar CSV",
            command=self._exportar_resultados,
            state="disabled",
        )
        self.boton_exportar.grid(row=0, column=1)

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

        self.localidad_consultada = localidad
        self._actualizar_resumen()
        self.boton_grafica.state(["!disabled"])
        self.boton_exportar.state(["!disabled"])
        self.estado.set(
            f"Consulta completada: {len(self.registros)} días de "
            f"{localidad['nombre']}."
        )

    def _actualizar_resumen(self):
        """Calcula y presenta los indicadores de la consulta actual."""
        resumen = calcular_resumen(self.registros)
        self.resumen_variables["numero_dias"].set(str(resumen["numero_dias"]))
        self.resumen_variables["temperatura_media"].set(
            self._formatear_medida(resumen["temperatura_media"])
        )
        self.resumen_variables["maxima_absoluta"].set(
            self._formatear_extremo(
                resumen["maxima_absoluta"],
                resumen["fecha_maxima"],
            )
        )
        self.resumen_variables["minima_absoluta"].set(
            self._formatear_extremo(
                resumen["minima_absoluta"],
                resumen["fecha_minima"],
            )
        )
        self.resumen_variables["amplitud_media"].set(
            self._formatear_medida(resumen["amplitud_media"])
        )

    def _mostrar_grafica(self):
        """Abre una ventana con las tres series de temperatura."""
        if not self.registros:
            self.estado.set("Realiza una consulta antes de mostrar la gráfica.")
            return

        nombre = (
            self.localidad_consultada["nombre"]
            if self.localidad_consultada
            else "la localidad seleccionada"
        )
        figura = crear_figura_temperaturas(self.registros, nombre)

        ventana = tk.Toplevel(self)
        ventana.title(f"Gráfica de temperaturas — {nombre}")
        ventana.geometry("900x550")
        ventana.minsize(700, 450)
        ventana.transient(self)

        lienzo = FigureCanvasTkAgg(figura, master=ventana)
        lienzo.draw()
        lienzo.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        ventana.lienzo_grafica = lienzo
        ventana.figura_grafica = figura

    def _exportar_resultados(self):
        """Permite elegir una ruta y exporta la consulta actual a CSV."""
        if not self.registros:
            self.estado.set("Realiza una consulta antes de exportar los datos.")
            return

        ruta = filedialog.asksaveasfilename(
            parent=self,
            title="Exportar resultados",
            initialdir=Path(__file__).resolve().parent / "resultados",
            initialfile=self._crear_nombre_exportacion(),
            defaultextension=".csv",
            filetypes=(("Archivos CSV", "*.csv"), ("Todos los archivos", "*.*")),
        )
        if not ruta:
            self.estado.set("Exportación cancelada.")
            return

        try:
            ruta_exportada = exportar_csv(self.registros, ruta)
        except (OSError, ValueError) as error:
            self.estado.set(f"No se pudo exportar el CSV: {error}")
            return

        self.estado.set(f"CSV exportado en: {ruta_exportada}")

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
        self.localidad_consultada = None
        self._reiniciar_resumen()

    def _reiniciar_resumen(self):
        """Limpia los indicadores y desactiva las acciones de resultados."""
        for variable in self.resumen_variables.values():
            variable.set("—")
        self.boton_grafica.state(["disabled"])
        self.boton_exportar.state(["disabled"])

    def _crear_nombre_exportacion(self):
        """Construye un nombre de archivo descriptivo y válido en Windows."""
        nombre = (
            self.localidad_consultada["nombre"]
            if self.localidad_consultada
            else "consulta"
        )
        municipio = nombre.strip().lower().replace(" ", "_")
        inicio = formatear_fecha(self.registros[0]["fecha"]).replace("/", "-")
        fin = formatear_fecha(self.registros[-1]["fecha"]).replace("/", "-")
        return f"temperaturas_{municipio}_{inicio}_{fin}.csv"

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

    @staticmethod
    def _formatear_medida(valor):
        """Prepara un indicador numérico expresado en grados Celsius."""
        if valor is None:
            return "—"
        numero = f"{valor:.2f}".rstrip("0").rstrip(".")
        return f"{numero} °C"

    @classmethod
    def _formatear_extremo(cls, valor, fecha):
        """Prepara un extremo térmico junto con la fecha en que ocurrió."""
        if valor is None or fecha is None:
            return "—"
        return f"{cls._formatear_medida(valor)}\n{formatear_fecha(fecha)}"


def main():
    """Inicia la aplicación de escritorio."""
    aplicacion = AplicacionMeteorologica()
    aplicacion.mainloop()


if __name__ == "__main__":
    main()

