# Bitácora de búsqueda bibliográfica

- **Proyecto:** Sistema híbrido de Machine Learning y NLP con Inteligencia Artificial Explicable para la detección temprana de anomalías en licitaciones del SEACE, sur del Perú 2022–2025.
- **Protocolo:** Revisión sistemática adaptada PRISMA 2020 (búsqueda inicial en semanas 3 y 4; auditoría consolidada el 22 de noviembre de 2026; actualización y verificación en vivo de tres referencias centrales el 27 de diciembre de 2026).
- **Idiomas:** Español e inglés. Ventana principal: 2020–2026, junto con artículos fundacionales de algoritmos y métricas (Liu et al., 2008; Saito & Rehmsmeier, 2015; Chen & Guestrin, 2016).

## Ecuaciones booleanas y bases consultadas

| # | Base / Repositorio | Ecuación booleana aplicada | Fecha | Registros brutos | Seleccionados (n = 111) |
|---:|---|---|---|---:|---:|
| 1 | OpenAlex / Crossref | `("public procurement" OR "contratación pública") AND ("corruption risk" OR "anomaly detection" OR "bid rigging") AND ("machine learning" OR "gradient boosting")` | 2026-11-22 | 94 | 42 |
| 2 | ScienceDirect / SpringerLink / Cambridge Core | `("public procurement" AND "early warning" AND ("SHAP" OR "explainable AI" OR "calibration"))` | 2026-11-22 | 56 | 28 |
| 3 | IEEE Xplore / ACM DL / arXiv / NeurIPS | `("XGBoost" OR "LightGBM" OR "BETO" OR "Isolation Forest" OR "TreeSHAP") AND ("imbalanced" OR "Spanish" OR "anomaly")` | 2026-11-22 | 38 | 19 |
| 4 | ALICIA / RENATI / Portales Oficiales (OCDE, CGR, OSCE/OECE) | `("SEACE" OR "OSCE" OR "contrataciones del Estado") AND ("nulidad" OR "corrupción" OR "riesgo" OR "Ley 32069")` | 2026-11-22 | 23 | 22 |
| 5 | Depuración de corpus previo | Revisión de 63 registros recopilados en semanas iniciales, descartando fuentes sin arbitraje y normativa derogada | 2026-11-22 | 63 | Integrados en cribado |

## Síntesis del cribado y verificación del 27/12/2026

1. **Identificación total:** 274 registros (63 heredados y 211 de búsqueda nueva).
2. **Cribado y elegibilidad:** Tras retirar duplicados y fuentes sin revisión por pares o texto completo verificable, quedaron **111 referencias únicas** organizadas en mi biblioteca de Zotero.
3. **Subconjunto núcleo en `B1_matriz_antecedentes.csv`:** 14 fuentes (12 artículos arbitrados y 2 organismos oficiales: OCDE y CGR). Además, verifiqué en vivo en el navegador tres referencias centrales de distintas áreas del proyecto: Fazekas y Kocsis (2020), Cañete et al. (2023) y Aas et al. (2021), con capturas guardadas en `B1_verificacion.png` y en los archivos individuales `B1_verif_rama1_dominio.png`, `B1_verif_rama2_nlp.png` y `B1_verif_rama3_xai.png`.
