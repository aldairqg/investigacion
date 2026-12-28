#!/usr/bin/env python3
"""Generador de manifiesto criptográfico SHA-256 para evidencias SIS233.
Compatible con ejecución aislada: python3 -I manifest.py evidencias
Usa exclusivamente la librería estándar de Python.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

REQUIRED_FILES = [
    "B1_matriz_antecedentes.csv",
    "B1_bitacora_busqueda.md",
    "B1_estado_del_arte.md",
    "B1_verificacion.png",
    "B2_diccionario_datos.csv",
    "B2_validez_confiabilidad.md",
    "B2_ficha_FAIR.md",
    "B3_hashes_crudos.txt",
    "B3_ficha_recoleccion.md",
    "B3_plan_proteccion_datos.md",
    "B4_ejecucion_limpia.md",
    "B4_diseno_experimental.md",
    "B4_resultados_brutos.csv",
    "B5_preparar_analizar.py",
    "B5_datos_procesados.csv",
    "B5_bitacora.csv",
    "B5_resultados.csv",
    "B5_sensibilidad.csv",
    "B6_fig1.png",
    "B6_fig2.png",
    "B6_generar_figuras.py",
    "B6_interpretacion.md",
    "B6_trazabilidad.csv",
    "B7_matriz_objetivo_hallazgo.csv",
    "B7_discusion_conclusiones.md",
    "B8_resumen_abstract.md",
    "B8_revista_objetivo.md",
    "B8_metodos.md",
    "B8_declaracion_IA.md",
    "B9_autoevaluacion_CTA.csv",
    "README.md",
    "B9_sustentacion.md",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Uso: python3 -I manifest.py <carpeta_evidencias>", file=sys.stderr)
        return 2
    evid_dir = Path(argv[1]).resolve()
    if not evid_dir.is_dir():
        print(f"ERROR: No existe el directorio {evid_dir}", file=sys.stderr)
        return 1

    missing = [name for name in REQUIRED_FILES if not (evid_dir / name).is_file()]
    entries = []
    sha_lines = []
    for p in sorted(evid_dir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(evid_dir).as_posix()
        if rel in ("manifest.json", "manifest_sha256.txt"):
            continue
        digest = sha256_file(p)
        size = p.stat().st_size
        entries.append({"archivo": rel, "bytes": size, "sha256": digest})
        sha_lines.append(f"{digest}  {rel}")

    payload = {
        "curso": "SIS233 Trabajo de Investigación",
        "estudiante": "Aldair Valentino Quispe Gutiérrez",
        "codigo": "222129",
        "generado_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "directorio": evid_dir.name,
        "total_archivos": len(entries),
        "requeridos_presentes": len(REQUIRED_FILES) - len(missing),
        "requeridos_total": len(REQUIRED_FILES),
        "faltantes": missing,
        "archivos": entries,
    }
    (evid_dir / "manifest.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (evid_dir / "manifest_sha256.txt").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

    print(
        f"[manifest.py] OK: {len(entries)} archivos registrados | "
        f"Requeridos: {payload['requeridos_presentes']}/{payload['requeridos_total']} | Faltantes: {len(missing)}"
    )
    if missing:
        print("FALTANTES:", missing, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
