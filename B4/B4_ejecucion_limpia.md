# Registro de ejecución en entorno limpio

- **Fecha y hora de ejecución (UTC):** `2026-12-28T02:50:27Z` (hora local Puno: `2026-12-27 21:50:27 -05:00`)
- **Repositorio clonado:** `entrega_examen_sis233/repositorio_sis233` (commit ejecutado: `6d79e5cf40a2`; ajuste visual de leyendas en figuras: `439a1316cf84`; actualización de `.gitignore`: `867fa6151e46`)
- **Carpeta limpia de clonación:** Clonación limpia en carpeta temporal aislada mediante `git clone`
- **Entorno y semilla:** Python `3.11.2`, dependencias declaradas en `requirements.txt` (`numpy`, `pandas`, `scipy`, `scikit-learn`, `openpyxl`, `matplotlib`), semilla aleatoria fija `SEED = 42`.
- **Comando único ejecutado:** `bash run_all.sh` (ejecuta `python3 B5_preparar_analizar.py` seguido de `python3 B6_generar_figuras.py`).
- **Duración total:** `90 segundos` (código de salida `0`).

## Qué corrió correctamente
1. Lectura íntegra de los 9 archivos crudos de `datos/crudos/` (`59,982` filas nacionales en los 6 Excel de CONOSCE Nulos/Desiertos 2023–2025 + `entidades_contratantes.csv`, `penalidades.csv` y `Proveedoressancionadosra.xlsx`).
2. Filtrado del universo `SUR-6` (`15,873` filas, `42` columnas *tidy*) y marcado sin borrado de las 8 reglas de bitácora (`B5_bitacora.csv`).
3. Comprobación de supuestos, contrastes no paramétricos, modelado fuera de tiempo (`Train: 7,757`, `Test: 4,125`) con *block bootstrap* (`B = 1,000` réplicas mensuales) y 5 escenarios de sensibilidad (`B5_resultados.csv`, `B5_sensibilidad.csv`, `B4_resultados_brutos.csv`).
4. Generación automática a 300 DPI de `B6_fig1.png` y `B6_fig2.png`.

## Qué incidencias aparecieron y cómo se resolvieron
1. **Advertencias de formato de fecha (`UserWarning` en `pd.to_datetime`):** Las fechas crudas en `penalidades.csv` y CONOSCE combinan formatos ISO y `dd/mm/yyyy`. Se verificó que `flag_fecha_invalida == 0` (0 fechas perdidas en `SUR-6`), garantizando parseo completo sin alterar los archivos crudos.
2. **Solapamiento visual menor en leyendas de `B6_fig1.png` y `B6_fig2.png`:** Detectado al inspeccionar las imágenes generadas; se ajustó la ubicación de la leyenda del Panel B fuera del eje inferior y se recortó el eje `log10(PEN)` a `[4.2, 8.5]` en `B6_generar_figuras.py` (`commit 439a1316cf84`), regenerando ambas figuras con éxito.
