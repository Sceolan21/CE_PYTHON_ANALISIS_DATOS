# Aplicación meteorológica con Open-Meteo

Aplicación gráfica de escritorio desarrollada con Python y Tkinter para
consultar temperaturas históricas de municipios españoles. Utiliza los
servicios gratuitos de geolocalización y archivo meteorológico de Open-Meteo.

El desarrollo completo está explicado en `../Guia_Proyecto_Final.ipynb`.

## Funcionalidades

- Búsqueda de municipios españoles y selección explícita de la localidad.
- Selección de fechas mediante calendarios en formato `DD/MM/AAAA`.
- Consulta de temperaturas medias, máximas y mínimas diarias.
- Tabla de resultados y resumen estadístico del periodo.
- Gráfica conjunta de las tres series de temperatura.
- Exportación a CSV con conservación de los valores ausentes.
- Peticiones en segundo plano para mantener activa la interfaz.
- Mensajes comprensibles ante fallos de conexión, HTTP o validación.
- Logs rotativos de 3 MB con diez copias de seguridad.
- 26 pruebas automáticas sin dependencia de Internet.

## API utilizadas

La **Geocoding API** recibe el nombre escrito y devuelve una respuesta JSON con
posibles localidades, país, región, latitud, longitud y zona horaria. La
aplicación muestra las coincidencias para que el usuario elija la correcta.

La **Historical Weather API** recibe las coordenadas y el intervalo de fechas.
Su objeto `daily` contiene listas paralelas de fechas, medias, máximas y
mínimas. Estas listas se validan y se combinan con `zip()` para producir un
registro por día. Los valores `None` se conservan como ausentes.

## Requisitos

- Python 3.14.10, versión empleada durante el desarrollo.
- Tkinter y Tcl/Tk disponibles en la instalación de Python.
- Conexión a Internet para las consultas reales.

Las dependencias externas se enumeran en `requirements.txt`:

- `requests`
- `tkcalendar`
- `matplotlib`

## Preparar el entorno

Desde la carpeta `meteorologia`:

```powershell
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Para trabajar con el notebook o regenerar las capturas, instala también las
dependencias de desarrollo:

```powershell
python -m pip install -r requirements-dev.txt
```

En Linux o macOS, la activación habitual es:

```bash
source .venv/bin/activate
```

## Ejecutar la aplicación

```powershell
python main.py
```

Flujo de uso:

1. Escribe un municipio y pulsa **Buscar**.
2. Selecciona expresamente una localidad de la lista.
3. Elige la fecha inicial y la final.
4. Pulsa **Consultar temperaturas**.
5. Revisa la tabla y el resumen.
6. Utiliza **Mostrar gráfica** o **Exportar CSV**.

La API histórica puede no ofrecer todavía datos de fechas muy recientes. Si
una consulta no devuelve datos, prueba con un intervalo anterior.

## Ejecutar las pruebas

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

Las 26 pruebas utilizan respuestas simuladas y directorios temporales: no
necesitan Internet, no abren la interfaz y no dejan archivos de prueba.

Para repetir los tres casos reales documentados en la entrega:

```powershell
python prueba_entrega.py
```

## Archivos generados

- `resultados/*.csv`: exportaciones realizadas por el usuario.
- `logs/meteorologia.log`: actividad y errores de ejecución.
- `logs/meteorologia.log.1` a `.10`: copias rotadas.
- `evidencias/`: capturas y comprobaciones de la entrega.

La carpeta `logs/`, el entorno virtual, las cachés y los archivos `.pyc` están
excluidos de Git.

## Estructura

```text
meteorologia/
├── main.py                    # interfaz, hilos, gráfica y logging
├── open_meteo.py              # acceso y normalización de las API
├── analisis.py                # estadísticas, fechas y exportación CSV
├── prueba_geocoding.py        # prueba de geolocalización
├── prueba_temperaturas.py     # prueba de temperaturas
├── prueba_analisis.py         # prueba de análisis y exportación
├── prueba_entrega.py          # tres consultas reales de entrega
├── generar_evidencias.py      # reproduce las imágenes de evidencia
├── tests/                     # pruebas automáticas
├── resultados/                # CSV generados
├── evidencias/                # documentación visual de la entrega
├── requirements.txt
└── requirements-dev.txt
```

## Entrega

La carpeta `evidencias` incluye la captura de la interfaz, la gráfica, el
resultado de las pruebas automáticas y las tres consultas reales. Antes de
entregar conviene ejecutar nuevamente las pruebas y comprobar que el CSV de
ejemplo se abre correctamente en una hoja de cálculo.

