# Tres consultas reales

Pruebas realizadas el 15 de diciembre de 2026 mediante
`python prueba_entrega.py`. Cada caso buscó primero una coincidencia exacta del
municipio y después consultó siete días de la API histórica.

## Prueba 1: Jaén

- Región: Andalucía.
- Periodo: 01/01/2025–07/01/2025.
- Días recibidos: 7.
- Temperatura media del periodo: 8,1 °C.
- Máxima absoluta: 15,8 °C.
- Mínima absoluta: 2,4 °C.

## Prueba 2: Cazorla

- Región: Andalucía.
- Periodo: 01/07/2025–07/07/2025.
- Días recibidos: 7.
- Temperatura media del periodo: 28,1 °C.
- Máxima absoluta: 36,2 °C.
- Mínima absoluta: 19,2 °C.

## Prueba 3: Santiago de Compostela

- Región: Comunidad Autónoma de Galicia.
- Periodo: 01/10/2025–07/10/2025.
- Días recibidos: 7.
- Temperatura media del periodo: 16,14 °C.
- Máxima absoluta: 26,4 °C.
- Mínima absoluta: 9,3 °C.

## Resultado

Los tres municipios fueron localizados correctamente y las tres consultas
devolvieron siete registros diarios con temperaturas media, máxima y mínima.
