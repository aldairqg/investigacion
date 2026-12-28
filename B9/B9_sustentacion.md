# Guion de sustentación y preguntas anticipadas

## Guion de cinco minutos

- **0:00–0:50 · Problema:** En la Macro Región Sur del Perú (SUR-6: Arequipa, Cusco, Moquegua, Puno, Tacna y Apurímac), el 22.41 % de las Licitaciones Públicas clásicas bajo el TUO de la Ley N.° 30225 (2022–abril 2025) terminó declarado nulo, mientras la supervisión estatal sigue apoyada en controles posteriores y reglas estáticas.
- **0:50–1:55 · Método:** Construí un almacén relacional anti-fuga congelado en la publicación de cada convocatoria (t0,A) con 72,867 ítems únicos y 63 variables (atributos del proceso, historial previo de la entidad, red societaria RNP seudonimizada con HMAC-SHA256, rezagos SIAF y texto). Evalué los modelos fuera de tiempo en ocho trimestres rolling-origin y prueba congelada 2025 con calibración de Platt, auditoría TreeSHAP e Isolation Forest integrados en el Score Compuesto de Riesgo (SCR 70/30).
- **1:55–3:10 · Resultado principal:** Los modelos supervisados calibrados superan de forma consistente a las heurísticas univariadas. En el censo de 2025 logran AP = 0.2969 (LP clásica) y AP = 0.2081 / AUC-ROC = 0.7056 (LP ampliada, donde la rama textual suma +0.0149 en AUC-ROC, IC 95 % [0.0059, 0.0239], p = 0.0012), concentrando 27.75 % de nulidades en el Top-5 %. En la réplica autocontenida B5 (n = 4,125), HistGBDT alcanza AP = 0.5724 (IC 95 % [0.5387, 0.6171], Lift@5% = 2.91×) frente a 0.4581 de la heurística (Delta AP = +0.1143, p < 0.001). TreeSHAP verificó aditividad exacta (<= 2.83e-06) y fidelidad superior al azar (Delta AUDC = -0.0796).
- **3:10–4:05 · Limitación principal:** Tres límites concretos: el bloqueo externo de descargas en Alfresco/SEACE acotó el OCR a seis expedientes locales; la etiqueta y_nulidad padece cifra oculta administrativa; y la entrada en vigencia de la Ley N.° 32069 en abril de 2025 generó deriva normativa (Delta AP = -0.1346).
- **4:05–5:00 · Siguiente paso:** Integrar el prototipo SCR mediante convenio con el OECE o la Contraloría para acceder internamente a los pliegos PDF completos, completar la auditoría ciega de 120 expedientes y recalibrar mensualmente bajo la Ley N.° 32069.

## Preguntas difíciles anticipadas

1. **¿Por qué usar un sistema híbrido si la regresión logística L2 compite de cerca en la réplica B5?**  
   En tablas compactas los modelos lineales regularizados son muy competitivos y por eso reporté el resultado tal cual salió. El enfoque híbrido se justifica porque mantiene ventaja sostenida sobre las heurísticas durante los ocho trimestres del censo de 63 variables, permite auditar cada expediente con TreeSHAP y suma Isolation Forest dentro de SCR para detectar casos atípicos inéditos que un modelo supervisado puro no prioriza.

2. **¿Cómo descarto fuga del futuro y falsas acusaciones contra una entidad?**  
   Todas las variables exigen fecha estrictamente anterior a `fecha_convocatoria` (t0,A), sin campos mutables posteriores como el estado vigente del RUC ni valores reservados. Además, SCR nunca califica un proceso como corrupción: ordena el 5 % superior para revisión humana experta.

3. **¿Qué ocurre con el modelo tras el cambio a la Ley N.° 32069 en abril de 2025?**  
   Al mezclar ambos regímenes en el análisis de sensibilidad, el AP cae -0.1346 porque cambian las modalidades (AS pasa a LPA) y sus tasas base. Por eso el sistema debe operar con monitoreo mensual de ECE y AP y recalibrarse conforme maduren expedientes del nuevo régimen.
