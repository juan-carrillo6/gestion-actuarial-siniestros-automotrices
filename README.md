cat << 'EOF' > README.md
# Gestión Actuarial de Siniestros Automotrices

## Resumen Ejecutivo
Proyecto enfocado en el modelado, almacenamiento relacional y análisis actuarial de siniestros automotrices. Integra una base de datos estructurada en SQLite con scripts en Python para el cálculo de métricas de severidad, frecuencia, reservas técnicas y generación de resúmenes ejecutivos para la toma de decisiones en suscripción y tarificación de seguros.

## Estructura del Repositorio
* `docs/`: Documento teórico y metodológico con el planteamiento del problema, marco actuarial y desarrollo paso a paso.
* `src/`: Scripts en Python (`siniestros_automotrices.py` y `portfolio_assets_analisis_actuarial_sqlite.py`) encargados del procesamiento, consultas SQL y cálculo actuarial.
* `data/`: Insumos y salidas tabulares del modelo (`outputs_resumen_ejecutivo_actuarial.csv`).

## Requisitos del Entorno
* **Lenguaje:** Python 3.9 o superior
* **Motor de Base de Datos:** SQLite 3 (incluido en la librería estándar de Python)
* **Librerías necesarias:** `pandas`, `numpy`

## Guía de Ejecución Paso a Paso
1. Descarga o clona este repositorio y abre una terminal en su carpeta principal.
2. Instala las dependencias requeridas ejecutando: `pip install pandas numpy`
3. Ejecuta los scripts del proyecto desde la carpeta raíz:
   * `python src/siniestros_automotrices.py`
   * `python src/portfolio_assets_analisis_actuarial_sqlite.py`
4. Consulta los resultados consolidados en `data/outputs_resumen_ejecutivo_actuarial.csv` y el sustento matemático en `docs/documento_teorico_metodologico.pdf`.
EOF