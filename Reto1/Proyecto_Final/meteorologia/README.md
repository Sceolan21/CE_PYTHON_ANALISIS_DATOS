# Aplicación meteorológica

Aplicación de escritorio desarrollada con Python y Tkinter para consultar temperaturas históricas mediante las API de Open-Meteo.

El desarrollo se documenta paso a paso en `../Guia_Proyecto_Final.ipynb`.

## Ejecutar las pruebas

Con el entorno virtual activado y desde esta carpeta:

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

Las pruebas utilizan respuestas simuladas, por lo que no necesitan conexión a
Internet ni abren la interfaz gráfica.

