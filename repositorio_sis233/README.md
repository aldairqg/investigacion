# Sistema híbrido de Machine Learning, NLP y XAI para la detección temprana de anomalías en licitaciones del SEACE (Macro Región Sur del Perú, 2022–2025)

**Autor:** Bach. Aldair Valentino Quispe Gutiérrez (Código UNAP: `222129`)  
**Curso:** SIS233: Trabajo de Investigación (Semestre 2026-II)  
**Institución:** Universidad Nacional del Altiplano – Puno · FIMEES · Escuela Profesional de Ingeniería de Sistemas  
**Licencia:** MIT (código fuente) · CC BY 4.0 (documentación) · Datos Abiertos del Estado Peruano / CONOSCE-OSCE (`datos/crudos/`)

---

## 1. Objetivo

Proporcionar un repositorio autocontenido y reproducible que, partiendo exclusivamente de los archivos oficiales crudos sin editar (`datos/crudos/`), construya un conjunto de datos en formato *tidy*, detecte y marque anomalías sin borrar registros, ejecute el análisis estadístico e inferencial fuera de tiempo (con intervalos de confianza al 95 % por *block bootstrap* y tamaño del efecto), evalúe la sensibilidad ante decisiones alternativas de depuración y regenere las figuras científicas de resultados a 300 DPI.

## 2. Estructura del repositorio

```text
repositorio_sis233/
├── datos/
│   ├── crudos/                     # 9 archivos oficiales CONOSCE/OSCE intactos (verificados por SHA-256)
│   └── procesados/                 # Salidas generadas automáticamente por B5_preparar_analizar.py
├── figuras/                        # B6_fig1.png y B6_fig2.png generadas por B6_generar_figuras.py
├── B5_preparar_analizar.py         # Preparación tidy, marcado de anomalías, inferencia y sensibilidad (SEED=42)
├── B6_generar_figuras.py           # Generación reproducible de figuras científicas (300 DPI)
├── run_all.sh                      # Comando único de regeneración integral
├── requirements.txt                # Dependencias mínimas verificadas (software libre)
├── LICENSE                         # Licencia MIT + nota de datos abiertos
└── README.md                       # Esta guía de reproducción
```

## 3. Instrucciones de ejecución en entorno limpio

```bash
# 1. Clonar el repositorio en una carpeta nueva
git clone <URL_O_RUTA_DEL_REPOSITORIO> sis233_limpio
cd sis233_limpio

# 2. Crear y activar entorno virtual limpio (Python 3.11+)
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Verificar integridad de los datos crudos (opcional)
sha256sum datos/crudos/*

# 4. Regenerar todos los datos procesados, tablas y figuras con un único comando
bash run_all.sh
```

## 4. Salidas regeneradas

- `datos/procesados/B5_datos_procesados.csv`: Conjunto *tidy* de la Macro Región Sur (`SUR-6`) con banderas `flag_*` sin borrado de filas.
- `datos/procesados/B5_bitacora.csv`: Bitácora formal de reglas de depuración justificadas *a priori*.
- `datos/procesados/B5_resultados.csv`: Verificación de supuestos, contrastes no paramétricos y desempeño predictivo fuera de tiempo con IC 95 % y tamaño del efecto.
- `datos/procesados/B5_sensibilidad.csv`: Análisis de sensibilidad en 4 decisiones alternativas de depuración y alcance.
- `datos/procesados/B4_resultados_brutos.csv`: Tabla de resultados brutos con fecha UTC de ejecución, semilla `42` y hash `commit` de Git.
- `figuras/B6_fig1.png` y `figuras/B6_fig2.png`: Figuras científicas a 300 DPI con título informativo, unidades, leyenda y trazabilidad.

## 5. Nota de alcance respecto al almacén censal completo de la tesis

Este repositorio compacto incluye 19 MB de archivos crudos oficiales del CONOSCE/OSCE (nulidades, desiertos, entidades y penalidades 2023–2025) para permitir la clonación y ejecución completa en menos de 1 minuto en cualquier equipo estándar. El censo completo de la tesis (`N = 72,867` ítems únicos bajo TUO Ley N.° 30225, `5.8 GB` crudos con convocatorias, adjudicaciones, RNP anonimizado con HMAC-SHA256, MEF-SIAF y CGR) sigue el mismo protocolo anti-fuga (t0,A, semilla `42`) del flujo ETL anti-fuga del almacén censal de la tesis.
