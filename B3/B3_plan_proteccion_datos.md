# Plan de gestión y protección de datos

## 1. Datos personales o sensibles presentes
Las bases administrativas del SEACE/CONOSCE tratan sobre entidades estatales y proveedores contratantes. Sin embargo, las tablas de proveedores sancionados, penalidades y conformación jurídica del Registro Nacional de Proveedores (`RNP`) incluyen RUC de personas naturales con negocio (prefijo `10`) y nombres de socios o representantes legales, protegidos por la Ley N.° 29733 y su reglamento (Congreso de la República del Perú, 2011; Ministerio de Justicia y Derechos Humanos [MINJUSDH], 2024).

## 2. Seudonimización y minimización
En el almacén censal (`rnp_socios_hmac.parquet`), los identificadores directos de socios y representantes se seudonimizaron con `HMAC-SHA256` usando una clave local almacenada fuera del repositorio, conservando únicamente métricas agregadas de red (`rnp_frac_prov_comparten_socio_prev_t0` y `rnp_max_grado_socio_prev_t0`). En `B5_datos_procesados.csv` se excluyeron nombres de contratistas y representantes, de modo que solo permanecen los RUC de entidades públicas y los atributos agregados del procedimiento. El puntaje `SCR` prioriza expedientes para revisión técnica y no atribuye responsabilidad legal ni perfila personas.

## 3. Consentimiento y marco legal
El estudio no requiere consentimiento individual porque todos los archivos provienen de registros públicos de difusión obligatoria regulados por la Ley de Transparencia y Acceso a la Información Pública y la normativa de contrataciones del Estado (Congreso de la República del Perú, 2002, 2024; MINJUSDH, 2019).

## 4. Respaldo y control de acceso
Los archivos originales se guardan en modo solo lectura dentro de mi equipo de trabajo local con acceso restringido y en una copia externa verificada con `SHA-256`. El repositorio preparado para publicación contiene únicamente tablas abiertas y excluye las claves HMAC y los archivos nominativos del RNP.
