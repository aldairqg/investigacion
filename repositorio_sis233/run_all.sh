#!/usr/bin/env bash
set -euo pipefail
python3 B5_preparar_analizar.py
python3 B6_generar_figuras.py
echo "[run_all] Pipeline completado exitosamente."
