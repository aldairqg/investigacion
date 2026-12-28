# Validez, confiabilidad y control experimental del artefacto

## 1. Qué mide el artefacto
El artefacto combina aprendizaje automático supervisado, procesamiento de lenguaje natural con respaldo de reconocimiento óptico, detección no supervisada (*Isolation Forest*) y explicabilidad *TreeSHAP*. En el instante exacto de publicación de cada convocatoria (`t0,A`), estima la probabilidad calibrada de que un ítem del sur del Perú (`SUR-6`) termine declarado nulo (`y_nulidad`) y calcula un puntaje compuesto (`SCR`) para priorizar el 5 % superior hacia revisión preventiva.

## 2. Controles experimentales verificados
1. **Control anti-fuga temporal (`t0,A` y `t0,B`):** Todas las tasas históricas de entidades, vínculos societarios del RNP (`FECHA_INICIO_VIGENCIA < t0`), informes de la CGR y rezagos presupuestales SIAF (`t-1`) se calculan con fecha anterior a `fecha_convocatoria`. Siguiendo los criterios de reproducibilidad de Kapoor y Narayanan (2023), se excluyeron campos mutables posteriores al corte (estado vigente del RUC en SUNAT, estado final del ítem y valor reservado en bienes y servicios).
2. **Estabilidad temporal:** El protocolo usa validación *rolling-origin* en 8 trimestres consecutivos (`2023Q3–2025Q1`) y una partición congelada fuera de tiempo (`Test 2025`, semilla `42`).
3. **Calibración probabilística:** La calibración de Platt mantiene `ECE <= 0.05` en validación (`ECE = 0.0017` y `Brier = 0.0672` en `Val 2024H2`), evitando sobreconfianza en los puntajes de árboles (Silva Filho et al., 2023).
4. **Verificación matemática y funcional de explicaciones:** `TreeSHAP` registró un error máximo de aditividad en *log-odds* de `2.83e-06` (`LP_CLASICA`) y `0.0` (`LP_AMPLIADA`), curvas de deleción superiores al azar (`Delta AUDC = -0.0796`, IC 95 % `[-0.0918, -0.0675]`) y estabilidad temporal `Jaccard@10 = 0.8182`. También se midió la sensibilidad condicional ante colinealidad (`RBO = 0.2542` y `0.3027`), en línea con las advertencias de Aas et al. (2021).
5. **Confiabilidad óptica OCR:** `PP-OCR` se validó localmente sobre 6 expedientes PDF oficiales del SEACE con inventario criptográfico `SHA-256` (Anexo C de la tesis).

## 3. Pendientes declarados
- **Codificación causal ciega manual (Anexo B):** La muestra estratificada de 120 expedientes anulados está seleccionada, pero su revisión jurídica manual por auditores externos queda pendiente para una fase institucional.
- **Descarga masiva de bases PDF desde Alfresco/SEACE:** Las restricciones de tasa del servidor externo impidieron procesar todo el universo de pliegos desde internet público, por lo que el módulo OCR quedó acotado a validación local.
