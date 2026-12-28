# Ficha de metadatos FAIR del conjunto de datos

Metadatos estructurados conforme a los principios FAIR y a las prácticas de datos abiertos en contratación pública (Nai et al., 2024; Open Contracting Partnership [OCP], 2024; Soylu et al., 2022):

| Principio FAIR | Campo mínimo | Valor verificable del proyecto |
|---|---|---|
| **Findable (Localizable)** | Identificador | `sis233-unap-seace-sur6-2022-2025-v1.0.0` (commits Git locales `6d79e5cf40a2` y `439a1316cf84`) |
| **Findable (Localizable)** | Alcance | Contrataciones públicas SEACE/CONOSCE, Macro Región Sur (Arequipa, Cusco, Moquegua, Puno, Tacna y Apurímac), 2022–2025 |
| **Accessible (Accesible)** | Licencia | Datos primarios: Licencia de Datos Abiertos del Estado Peruano (CONOSCE/OSCE). Código: `MIT`. Documentación: `CC BY 4.0` |
| **Accessible (Accesible)** | Acceso | Descarga abierta vía HTTPS desde CONOSCE/OECE; paquete autocontenido en `repositorio_sis233/` |
| **Interoperable (Interoperable)** | Formatos abiertos | `CSV` (UTF-8, formato *tidy* RFC 4180), `Parquet`, `JSON` y `DuckDB`, legibles con software libre |
| **Interoperable (Interoperable)** | Estándares | Estándar `OCDS`, catálogo `CUBSO`, códigos `CUI` (Invierte.pe), `SIAF` (MEF) y fechas ISO 8601 |
| **Reusable (Reutilizable)** | Procedencia | Registros oficiales de OSCE/OECE (CONOSCE), MEF, CGR, RNP y SUNAT, corte `2026-11-26`; hashes `SHA-256` en `B3_hashes_crudos.txt` |
| **Reusable (Reutilizable)** | Versión | `v1.0.0-sur6-sis233` (`2026-12-27`), semilla `42`, sin alterar los archivos crudos |
