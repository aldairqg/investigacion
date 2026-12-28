# SIS233: Trabajo de Investigación

**Proyecto:** Sistema híbrido de Machine Learning y NLP con Inteligencia Artificial Explicable para la detección temprana de anomalías en licitaciones del SEACE, sur del Perú 2022-2025  
**Autor:** Aldair Valentino Quispe Gutiérrez (Código: `222129`)  
**Institución:** Universidad Nacional del Altiplano - Puno · FIMEES · Escuela Profesional de Ingeniería de Sistemas  
**Curso:** SIS233: Trabajo de Investigación (Semestre 2026-II)

## Entregables principales

- [Informe_Final_SIS233_Quispe_Gutierrez.docx](Informe_Final_SIS233_Quispe_Gutierrez.docx): Informe final completo en formato Word con citas activas de Zotero (APA 7).
- [Entrega_SIS233_222129_Quispe_Gutierrez.zip](https://github.com/aldairqg/investigacion/releases/tag/v1.0): Paquete consolidado de entrega (publicado en Releases `v1.0`).
- [repositorio_sis233/](repositorio_sis233/): Repositorio reproducible autocontenido con datos crudos intactos (`datos/crudos/`), scripts y comando único de ejecución.
- [manifest.json](manifest.json) y [manifest_sha256.txt](manifest_sha256.txt): Manifiesto criptográfico SHA-256 de los archivos de evidencia (generado con [manifest.py](manifest.py)).

## Evidencias organizadas por bloques (B1 a B9)

| Bloque | Carpeta | Contenido principal |
|---|---|---|
| Bloque 1 | [B1/](B1/) | Matriz de antecedentes (`CSV` y `XLSX`), bitácora de búsqueda, estado del arte y capturas de verificación en vivo (`B1_verificacion.png` y capturas individuales). |
| Bloque 2 | [B2/](B2/) | Diccionario de datos (`96` variables), ficha de validez y confiabilidad, y metadatos FAIR. |
| Bloque 3 | [B3/](B3/) | Hashes SHA-256 de datos crudos, ficha de recolección y plan de gestión y protección de datos. |
| Bloque 4 | [B4/](B4/) | Registro de ejecución en entorno limpio, diseño experimental con amenazas a la validez y tabla de resultados brutos. |
| Bloque 5 | [B5/](B5/) | Script `B5_preparar_analizar.py`, dataset procesado en formato tidy, bitácora de reglas, resultados estadísticos y sensibilidad. |
| Bloque 6 | [B6/](B6/) | Figuras científicas (`B6_fig1.png`, `B6_fig2.png`), script `B6_generar_figuras.py`, interpretación y tabla de trazabilidad. |
| Bloque 7 | [B7/](B7/) | Matriz objetivo-hallazgo-afirmación, discusión, conclusiones y trabajo futuro. |
| Bloque 8 | [B8/](B8/) | Resumen y abstract, revista objetivo verificada, sección de métodos y declaración de uso de herramientas de IA (Anexo 01). |
| Bloque 9 | [B9/](B9/) | Autoevaluación de la Cadena de Trazabilidad Analítica (CTA) y guion de sustentación con preguntas anticipadas. |

## Reproducción rápida

```bash
cd repositorio_sis233
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
bash run_all.sh
```

## Verificación de integridad

Los resúmenes SHA-256 de los archivos de evidencia están registrados en [manifest_sha256.txt](manifest_sha256.txt) y [manifest.json](manifest.json). Los 9 archivos oficiales crudos del CONOSCE/OSCE dentro de `repositorio_sis233/datos/crudos/` corresponden a la verificación en `B3/B3_hashes_crudos.txt`.
