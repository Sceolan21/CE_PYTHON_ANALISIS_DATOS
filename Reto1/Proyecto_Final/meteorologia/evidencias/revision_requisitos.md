# Revisión final contra la guía

## Funcionalidad obligatoria

- [x] Campo para introducir un municipio.
- [x] Consulta de geolocalización con timeout y control HTTP.
- [x] Lista de coincidencias sin elección automática.
- [x] Conservación de latitud, longitud y zona horaria.
- [x] Dos calendarios y validación del orden de las fechas.
- [x] Consulta de temperaturas históricas con timeout y control HTTP.
- [x] Tabla con fecha, media, máxima y mínima.
- [x] Conservación de `None` como dato ausente.
- [x] Exportación CSV mediante diálogo de guardado.
- [x] Área de mensajes de estado y errores.
- [x] Peticiones en hilos y actualización de Tkinter desde el hilo principal.
- [x] Resumen estadístico y gráfica de las tres temperaturas.

## Ampliaciones implementadas

- [x] País y región de cada coincidencia.
- [x] Indicador de espera y controles bloqueados durante la petición.
- [x] Número de días, media, extremos y amplitud térmica.
- [x] Nombre de CSV sugerido a partir del municipio y las fechas.
- [x] Logs rotativos de 3 MB y diez copias.
- [x] 26 pruebas automáticas aisladas de Internet.

## Elementos de entrega

- [x] Ficheros fuente de Python.
- [x] `requirements.txt` y `requirements-dev.txt`.
- [x] CSV generado por la aplicación.
- [x] Captura de la interfaz funcionando.
- [x] Gráfica de las tres temperaturas.
- [x] Explicación de las API y del procesamiento JSON en el README.
- [x] Tres pruebas con municipios o intervalos distintos.
- [x] Descripción de los errores gestionados.
- [x] Guía de desarrollo y preguntas de reflexión en el notebook.

## Archivos que no deben entregarse

`.venv`, `__pycache__`, `*.pyc`, `.ipynb_checkpoints`, `.env` y `logs/` están
excluidos mediante `.gitignore`.
