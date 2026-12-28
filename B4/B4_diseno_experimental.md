# Diseño experimental y amenazas a la validez

## 1. Hipótesis experimentales contrastadas
- **HE1 (Ablación textual/documental):** Incorporar representaciones textuales y metadatos OCDS (`M_tab+NLP`, `M_hibrido`) mejora el ordenamiento discriminativo (`AP` y `AUC-ROC`) respecto al modelo puramente tabular (`M_tab`) en `t0,A`.
- **HE2 (Supervisados calibrados vs. líneas base):** Los clasificadores de árboles potenciados calibrados (`XGBoost`/`LightGBM`/`HistGBDT` con calibración de Platt, sin `SMOTE`) superan a reglas heurísticas univariadas y compiten con regresión logística L2 conservando `ECE <= 0.05`.
- **HE3 (Explicabilidad auditable `TreeSHAP`):** Las atribuciones `TreeSHAP` cumplen aditividad exacta, superan al azar en curvas de deleción/inserción (`AUDC`/`AUIC`) y mantienen estabilidad temporal `RBO >= 0.70` en el *top-10*.
- **Verificación técnica OE4 (`SCR`):** Sensibilidad paramétrica del Score Compuesto de Riesgo `SCR = w1 * p_cal + w2 * s_IF` para `w1 ∈ {0.5, 0.7, 0.8, 0.9, 1.0}`.

## 2. Variables, condiciones comparadas y repeticiones
- **Variable dependiente primaria:** `y_nulidad ∈ {0, 1}` (ítem declarado nulo dentro del horizonte de madurez `H = 180 días`).
- **Variables independientes:** 63 predictores estructurados/relacionales estrictamente pre-`t0,A` en el almacén censal de la tesis (y 20 predictores base reproducidos directamente desde los 9 crudos en `B5_preparar_analizar.py`).
- **Condiciones comparadas:** (i) Heurística univariada (`tasa histórica de nulidad de la entidad pre-t0`), (ii) Regresión Logística penalizada L2 calibrada con Platt, (iii) Árboles potenciados (`XGBoost`/`LightGBM` en tesis; `HistGBDT` en script autocontenido) calibrados con Platt, más contraste con/sin `SMOTE` y ablación `M_tab` vs. `M_hibrido`.
- **Esquema de repeticiones y justificación:** En lugar de validación cruzada aleatoria (que viola el orden causal del tiempo), se emplea **validación temporal *rolling-origin* en 8 ventanas trimestrales** (`2023Q3–2025Q1`) más prueba congelada fuera de tiempo (`2024H2–2025`), con **`B = 1,000` (y `2,000` en tesis) réplicas de *block bootstrap* por bloques mensuales** y semilla fija `SEED = 42` para capturar la dependencia intra-mes sin inflar la precisión aparente.

## 3. Cuatro amenazas a la validez y control/declaración

| Tipo de validez | Amenaza concreta identificada | Control aplicado o declaración explícita |
|---|---|---|
| **Validez interna** | Fuga temporal (*data leakage*) por variables mutables post-convocatoria (estado final del ítem, estado RUC SUNAT vigente o adjudicaciones posteriores). | Corte estricto `t0,A`: todo historial de entidad, penalidad, sanción y red RNP exige `fecha < fecha_convocatoria`; variables post-`t0` prohibidas y auditadas automáticamente. |
| **Validez externa** | Quiebre normativo del 22/04/2025 (transición TUO Ley N.° 30225 a Ley N.° 32069) y delimitación geográfica a los 6 departamentos de `SUR-6`. | Separación explícita Pre vs. Post Ley N.° 32069 (`Alt 1` confirma caída de `AP` de `-0.1346`), prueba placebo sin reforma y pruebas de sensibilidad territorial (`SUR-5`, `SUR-7`, sin entidades Lima). |
| **Validez de constructo** | Cifra oculta (*dark figure*): `y_nulidad` captura irregularidades formalmente declaradas nulas, no colusión encubierta exitosa; además existe censura por derecha en procesos recientes. | Se declara explícitamente que el modelo mide riesgo administrativo observable (no fraude probado); se fija horizonte de madurez `H = 180 días` (con sensibilidad `H = 365 días`) y se agrega `IsolationForest` no supervisado en `SCR`. |
| **Validez de conclusión estadística** | Desbalance de clases, fuerte asimetría/heterocedasticidad de montos y correlación temporal intra-mes que invalidan pruebas paramétricas ingenuas. | Pruebas formales de supuestos (D'Agostino-Pearson, Levene), uso de `AP` (PR-AUC), Mann-Whitney con `r_rb`, *block bootstrap* mensual para IC 95 %, prueba de DeLong y corrección de comparaciones múltiples. |
