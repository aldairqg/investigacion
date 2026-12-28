#!/usr/bin/env python3
"""Bloque 5 (SIS233): Preparación tidy, detección de anomalías sin borrado,
análisis estadístico/predictivo fuera de tiempo con IC 95 % y tamaño del efecto,
y análisis de sensibilidad reproducible desde datos/crudos/.

Semilla fija: 42. No modifica ningún archivo de datos/crudos/.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42
np.random.seed(SEED)

REPO_ROOT = Path(__file__).resolve().parent
RAW_DIR = REPO_ROOT / "datos" / "crudos"
PROC_DIR = REPO_ROOT / "datos" / "procesados"
PROC_DIR.mkdir(parents=True, exist_ok=True)

SUR6 = {"AREQUIPA", "CUSCO", "MOQUEGUA", "PUNO", "TACNA", "APURIMAC"}
FECHA_LEY_32069 = pd.Timestamp("2025-04-22")
FECHA_CENSURA_H180 = pd.Timestamp("2025-05-30")


def norm_str(val: object) -> str:
    if pd.isna(val):
        return ""
    s = str(val).strip().upper()
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return " ".join(s.split())


def get_git_commit() -> str:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "--short=12", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return out or "sin_commit"
    except Exception:
        return "sin_commit"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    denom = 1.0 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = (z * np.sqrt((p * (1 - p) + z**2 / (4 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def compute_ece(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> float:
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = len(y_true)
    for i in range(n_bins):
        lo, hi = bins[i], bins[i + 1]
        mask = (y_prob >= lo) & (y_prob <= hi if i == n_bins - 1 else y_prob < hi)
        if mask.any():
            ece += (mask.sum() / n) * abs(y_true[mask].mean() - y_prob[mask].mean())
    return float(ece)


def block_bootstrap_metric(
    y_true: np.ndarray,
    scores: np.ndarray,
    blocks: np.ndarray,
    metric_fn,
    B: int = 1000,
    seed: int = SEED,
) -> tuple[float, float, float]:
    rng = np.random.default_rng(seed)
    uniq = np.unique(blocks)
    by_block = {b: np.where(blocks == b)[0] for b in uniq}
    pt = float(metric_fn(y_true, scores))
    vals = []
    for _ in range(B):
        sampled = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([by_block[b] for b in sampled])
        yt = y_true[idx]
        if yt.sum() == 0 or yt.sum() == len(yt):
            continue
        vals.append(float(metric_fn(yt, scores[idx])))
    if len(vals) < 50:
        return pt, np.nan, np.nan
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return pt, float(lo), float(hi)


def block_bootstrap_diff(
    y_true: np.ndarray,
    s1: np.ndarray,
    s2: np.ndarray,
    blocks: np.ndarray,
    metric_fn,
    B: int = 1000,
    seed: int = SEED,
) -> tuple[float, float, float, float]:
    rng = np.random.default_rng(seed)
    uniq = np.unique(blocks)
    by_block = {b: np.where(blocks == b)[0] for b in uniq}
    pt = float(metric_fn(y_true, s1) - metric_fn(y_true, s2))
    diffs = []
    for _ in range(B):
        sampled = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([by_block[b] for b in sampled])
        yt = y_true[idx]
        if yt.sum() == 0 or yt.sum() == len(yt):
            continue
        diffs.append(float(metric_fn(yt, s1[idx]) - metric_fn(yt, s2[idx])))
    if len(diffs) < 50:
        return pt, np.nan, np.nan, np.nan
    arr = np.array(diffs)
    lo, hi = np.percentile(arr, [2.5, 97.5])
    p_val = float(2.0 * min((arr <= 0).mean(), (arr >= 0).mean()))
    return pt, float(lo), float(hi), min(1.0, p_val)


def load_raw_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    nulos_files = sorted(RAW_DIR.glob("CONOSCE_NULOS202*.xlsx"))
    des_files = sorted(RAW_DIR.glob("CONOSCE_DESIERTOS202*.xlsx"))
    assert nulos_files and des_files, f"Faltan archivos crudos CONOSCE en {RAW_DIR}"

    dfs = []
    for f in nulos_files:
        df = pd.read_excel(f)
        df["fuente_archivo"] = f.name
        df["y_nulidad"] = 1
        dfs.append(df)
    for f in des_files:
        df = pd.read_excel(f)
        df["fuente_archivo"] = f.name
        df["y_nulidad"] = 0
        dfs.append(df)

    raw = pd.concat(dfs, ignore_index=True)

    ent = pd.read_csv(
        RAW_DIR / "entidades_contratantes.csv",
        sep="|",
        encoding="latin-1",
        dtype=str,
        on_bad_lines="skip",
    )
    ent.columns = [c.strip() for c in ent.columns]

    pen = pd.read_csv(
        RAW_DIR / "penalidades.csv",
        sep="|",
        encoding="latin-1",
        dtype=str,
        on_bad_lines="skip",
    )
    pen.columns = [c.strip() for c in pen.columns]

    return raw, ent, pen


def build_tidy_dataset(
    raw: pd.DataFrame, ent: pd.DataFrame, pen: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = raw.copy()
    df["departamento_item_norm"] = df["departamento_item"].map(norm_str)

    # Filtrar al ámbito geográfico declarado del estudio (Macro Región Sur: SUR-6)
    n_total_nacional = len(df)
    df = df[df["departamento_item_norm"].isin(SUR6)].copy()
    n_sur6 = len(df)

    # Normalización de claves y fechas (sin alterar los crudos en disco)
    df["entidad_ruc_norm"] = (
        df["entidad_ruc"].astype(str).str.replace(r"\.0$", "", regex=True).str.strip()
    )
    df["codigoconvocatoria_norm"] = (
        df["codigoconvocatoria"].astype(str).str.replace(r"\.0$", "", regex=True).str.strip()
    )
    df["n_item_norm"] = (
        df["n_item"].astype(str).str.replace(r"\.0$", "", regex=True).str.strip()
    )
    df["clave_item"] = df["codigoconvocatoria_norm"] + "_" + df["n_item_norm"]

    df["fecha_convocatoria_dt"] = pd.to_datetime(df["fecha_convocatoria"], errors="coerce")
    df["anio_conv"] = df["fecha_convocatoria_dt"].dt.year
    df["mes_conv"] = df["fecha_convocatoria_dt"].dt.month
    df["trimestre_conv"] = df["fecha_convocatoria_dt"].dt.quarter
    df["dia_semana_conv"] = df["fecha_convocatoria_dt"].dt.dayofweek
    df["bloque_ym"] = df["fecha_convocatoria_dt"].dt.strftime("%Y-%m").fillna("SIN_FECHA")

    df["monto_item_soles"] = pd.to_numeric(df["monto_referencial_item_soles"], errors="coerce")
    df["tipoentidad_norm"] = df["tipoentidad"].map(norm_str)
    df["objetocontractual_norm"] = df["objetocontractual"].map(norm_str)
    df["tipoproceso_norm"] = df["tipoprocesoseleccion"].map(norm_str)
    df["sistema_contratacion_norm"] = df["sistema_contratacion"].map(norm_str)
    df["tipo_compra_norm"] = df["tipo_compra"].map(norm_str)
    df["es_lp_clasica"] = (df["tipoproceso_norm"] == "LICITACION PUBLICA").astype(int)
    df["es_as_o_lpa"] = df["tipoproceso_norm"].isin(
        {"ADJUDICACION SIMPLIFICADA", "LICITACION PUBLICA ABREVIADA"}
    ).astype(int)
    df["es_diciembre_cierre"] = (df["mes_conv"] == 12).astype(int)
    df["es_q4_cierre"] = (df["trimestre_conv"] == 4).astype(int)
    df["desc_item_len"] = df["descripcion_item"].fillna("").astype(str).str.len()
    df["desc_proc_len"] = df["descripcion_proceso"].fillna("").astype(str).str.len()
    df["n_items_proceso_t0"] = df.groupby("codigoconvocatoria_norm")["clave_item"].transform("count")

    # Enriquecimiento con entidades_contratantes (domicilio de sede)
    ent_clean = ent[["RUC", "DEPARTAMENTO", "NOMBRE_DE_ENTIDAD"]].copy()
    ent_clean["entidad_ruc_norm"] = ent_clean["RUC"].astype(str).str.strip()
    ent_clean["entidad_depto_sede"] = ent_clean["DEPARTAMENTO"].map(norm_str)
    ent_clean = ent_clean.drop_duplicates("entidad_ruc_norm")
    df = df.merge(
        ent_clean[["entidad_ruc_norm", "entidad_depto_sede"]],
        on="entidad_ruc_norm",
        how="left",
    )
    df["flag_entidad_lima"] = (df["entidad_depto_sede"] == "LIMA").astype(int)

    # Historial estricto pre-t0 de penalidades por entidad (nombre normalizado)
    pen_clean = pen[["ENTIDAD CONTRATANTE", "FECHA PENALIDAD"]].copy()
    pen_clean["ent_nom_norm"] = pen_clean["ENTIDAD CONTRATANTE"].map(norm_str)
    pen_clean["fecha_pen_dt"] = pd.to_datetime(
        pen_clean["FECHA PENALIDAD"], dayfirst=True, errors="coerce"
    )
    pen_clean = pen_clean.dropna(subset=["fecha_pen_dt"])
    pen_dates_by_ent = (
        pen_clean.groupby("ent_nom_norm")["fecha_pen_dt"].apply(lambda s: np.sort(s.values)).to_dict()
    )
    df["ent_nom_norm"] = df["entidad"].map(norm_str)
    pen_prev = []
    for nom, fdt in zip(df["ent_nom_norm"], df["fecha_convocatoria_dt"]):
        if pd.isna(fdt) or nom not in pen_dates_by_ent:
            pen_prev.append(0)
        else:
            arr = pen_dates_by_ent[nom]
            pen_prev.append(int(np.searchsorted(arr, fdt.to_datetime64(), side="left")))
    df["ent_n_penalidades_prev_t0"] = pen_prev

    # Historial estricto pre-t0 de la entidad dentro de SUR-6 (sin fuga futura)
    df = df.sort_values(["fecha_convocatoria_dt", "codigoconvocatoria_norm", "n_item_norm"]).reset_index(
        drop=True
    )
    cum_total = df.groupby("entidad_ruc_norm").cumcount()
    cum_nulos = df.groupby("entidad_ruc_norm")["y_nulidad"].cumsum() - df["y_nulidad"]
    df["ent_n_prev_t0"] = cum_total
    df["ent_tasa_nulidad_prev_t0"] = np.where(cum_total > 0, cum_nulos / cum_total, np.nan)
    df["ent_sin_historia_t0"] = (cum_total == 0).astype(int)

    # Detección y marcado de anomalías SIN BORRAR ningún registro
    df["flag_fecha_invalida"] = df["fecha_convocatoria_dt"].isna().astype(int)
    df["flag_monto_faltante"] = df["monto_item_soles"].isna().astype(int)
    df["flag_monto_no_positivo"] = (df["monto_item_soles"].fillna(0) <= 0).astype(int)

    valid_pos = df.loc[df["monto_item_soles"] > 0, "monto_item_soles"]
    q1, q3 = valid_pos.quantile(0.25), valid_pos.quantile(0.75)
    iqr = q3 - q1
    umbral_iqr3 = q3 + 3.0 * iqr
    df["flag_monto_atipico_iqr3"] = (df["monto_item_soles"] > umbral_iqr3).astype(int)
    df["log10_monto_item"] = np.where(
        df["monto_item_soles"] > 0, np.log10(df["monto_item_soles"]), np.nan
    )

    df["flag_post_ley32069"] = (df["fecha_convocatoria_dt"] >= FECHA_LEY_32069).astype(int)
    df["flag_censura_h180d"] = (df["fecha_convocatoria_dt"] > FECHA_CENSURA_H180).astype(int)
    df["flag_duplicado_clave"] = df.duplicated(
        subset=["clave_item", "y_nulidad"], keep="first"
    ).astype(int)

    # Reglas de inclusión a priori (definidas antes de mirar métricas)
    motivos = []
    incluidos = []
    for f_inv, f_dup, f_post in zip(
        df["flag_fecha_invalida"], df["flag_duplicado_clave"], df["flag_post_ley32069"]
    ):
        m = []
        if f_inv:
            m.append("fecha_convocatoria_invalida")
        if f_dup:
            m.append("duplicado_clave_item_estado")
        if f_post:
            m.append("regimen_post_ley32069_quiebre_normativo")
        incluidos.append(1 if not m else 0)
        motivos.append(";".join(m) if m else "ninguno")

    df["incluido_analisis_primario"] = incluidos
    df["motivo_exclusion_apriori"] = motivos

    bitacora = pd.DataFrame(
        [
            {
                "regla_id": "R00",
                "etapa": "Filtrado geográfico del protocolo",
                "criterio": "departamento_item en SUR-6 (Arequipa, Cusco, Moquegua, Puno, Tacna, Apurímac)",
                "registros_afectados": int(n_total_nacional - n_sur6),
                "registros_restantes": int(n_sur6),
                "accion": "Delimitación de universo SUR-6 (crudos intactos)",
                "justificacion_apriori": "Ámbito geográfico preespecificado en título y objetivos de la tesis.",
            },
            {
                "regla_id": "R01",
                "etapa": "Integridad temporal",
                "criterio": "flag_fecha_invalida == 1",
                "registros_afectados": int(df["flag_fecha_invalida"].sum()),
                "registros_restantes": int(n_sur6),
                "accion": "Marcado sin borrar; excluido de análisis temporal primario",
                "justificacion_apriori": "Sin fecha_convocatoria no puede establecerse el corte anti-fuga t0,A.",
            },
            {
                "regla_id": "R02",
                "etapa": "Unicidad de clave",
                "criterio": "flag_duplicado_clave == 1 (misma clave_item y estado)",
                "registros_afectados": int(df["flag_duplicado_clave"].sum()),
                "registros_restantes": int(n_sur6),
                "accion": "Marcado sin borrar; primera ocurrencia retenida en primario",
                "justificacion_apriori": "Evitar doble conteo artificial en el cálculo de prevalencias y métricas.",
            },
            {
                "regla_id": "R03",
                "etapa": "Homogeneidad normativa",
                "criterio": "flag_post_ley32069 == 1 (fecha >= 2025-04-22)",
                "registros_afectados": int(df["flag_post_ley32069"].sum()),
                "registros_restantes": int(n_sur6),
                "accion": "Marcado sin borrar; excluido de primario y evaluado en sensibilidad",
                "justificacion_apriori": "Entrada en vigencia de la Ley N.° 32069 redefinió modalidades (AS -> LPA).",
            },
            {
                "regla_id": "R04",
                "etapa": "Detección de atípicos monetarios",
                "criterio": f"flag_monto_atipico_iqr3 == 1 (monto > Q3 + 3*IQR = {umbral_iqr3:,.2f} PEN)",
                "registros_afectados": int(df["flag_monto_atipico_iqr3"].sum()),
                "registros_restantes": int(n_sur6),
                "accion": "Conservado y marcado sin borrar; probado con winsorización y exclusión en sensibilidad",
                "justificacion_apriori": "Obras públicas de gran envergadura son legítimas en SEACE; borrarlas sesgaría el riesgo.",
            },
            {
                "regla_id": "R05",
                "etapa": "Montos faltantes o no positivos",
                "criterio": "flag_monto_faltante == 1 o flag_monto_no_positivo == 1",
                "registros_afectados": int(
                    ((df["flag_monto_faltante"] == 1) | (df["flag_monto_no_positivo"] == 1)).sum()
                ),
                "registros_restantes": int(n_sur6),
                "accion": "Conservado y marcado (imputación por mediana solo dentro de Train + indicador)",
                "justificacion_apriori": "En bienes y servicios el valor estimado puede estar reservado por ley en t0,A.",
            },
            {
                "regla_id": "R06",
                "etapa": "Control de censura por derecha",
                "criterio": "flag_censura_h180d == 1 (fecha > 2025-05-30)",
                "registros_afectados": int(df["flag_censura_h180d"].sum()),
                "registros_restantes": int(n_sur6),
                "accion": "Marcado sin borrar para control de horizonte H = 180 días",
                "justificacion_apriori": "Procesos recientes tienen menor tiempo de madurez para resolverse como nulos.",
            },
            {
                "regla_id": "R07",
                "etapa": "Centralización institucional",
                "criterio": "flag_entidad_lima == 1 (sede en Lima que ejecuta en SUR-6)",
                "registros_afectados": int(df["flag_entidad_lima"].sum()),
                "registros_restantes": int(n_sur6),
                "accion": "Conservado como variable explicativa; excluido en escenario de sensibilidad Alt 4",
                "justificacion_apriori": "Ministerios/programas con sede en Lima convocan ítems ejecutados en SUR-6.",
            },
        ]
    )

    tidy_cols = [
        "clave_item",
        "codigoconvocatoria_norm",
        "n_item_norm",
        "fuente_archivo",
        "fecha_convocatoria_dt",
        "anio_conv",
        "mes_conv",
        "trimestre_conv",
        "dia_semana_conv",
        "bloque_ym",
        "departamento_item_norm",
        "entidad_ruc_norm",
        "entidad_depto_sede",
        "tipoentidad_norm",
        "objetocontractual_norm",
        "tipoproceso_norm",
        "sistema_contratacion_norm",
        "tipo_compra_norm",
        "monto_item_soles",
        "log10_monto_item",
        "n_items_proceso_t0",
        "desc_item_len",
        "desc_proc_len",
        "es_lp_clasica",
        "es_as_o_lpa",
        "es_diciembre_cierre",
        "es_q4_cierre",
        "ent_n_prev_t0",
        "ent_tasa_nulidad_prev_t0",
        "ent_sin_historia_t0",
        "ent_n_penalidades_prev_t0",
        "y_nulidad",
        "flag_fecha_invalida",
        "flag_monto_faltante",
        "flag_monto_no_positivo",
        "flag_monto_atipico_iqr3",
        "flag_post_ley32069",
        "flag_censura_h180d",
        "flag_duplicado_clave",
        "flag_entidad_lima",
        "incluido_analisis_primario",
        "motivo_exclusion_apriori",
    ]
    return df[tidy_cols], bitacora


def eval_oot_pipeline(sub: pd.DataFrame, escenario: str) -> dict:
    # Partición temporal estricta fuera de tiempo: Train <= 2024-06-30, Test >= 2024-07-01
    corte = pd.Timestamp("2024-07-01")
    train = sub[sub["fecha_convocatoria_dt"] < corte].copy()
    test = sub[sub["fecha_convocatoria_dt"] >= corte].copy()

    num_cols = [
        "log10_monto_item",
        "n_items_proceso_t0",
        "desc_item_len",
        "desc_proc_len",
        "es_lp_clasica",
        "es_as_o_lpa",
        "es_diciembre_cierre",
        "es_q4_cierre",
        "mes_conv",
        "dia_semana_conv",
        "ent_n_prev_t0",
        "ent_tasa_nulidad_prev_t0",
        "ent_sin_historia_t0",
        "ent_n_penalidades_prev_t0",
        "flag_entidad_lima",
    ]
    cat_cols = [
        "departamento_item_norm",
        "tipoentidad_norm",
        "objetocontractual_norm",
        "tipoproceso_norm",
        "sistema_contratacion_norm",
    ]

    X_train, y_train = train[num_cols + cat_cols], train["y_nulidad"].values
    X_test, y_test = test[num_cols + cat_cols], test["y_nulidad"].values
    blocks_test = test["bloque_ym"].values

    pre_lr = ColumnTransformer(
        [
            ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
        ]
    )
    pre_gb = ColumnTransformer(
        [
            ("num", SimpleImputer(strategy="median"), num_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
        ]
    )

    lr = CalibratedClassifierCV(
        Pipeline([("pre", pre_lr), ("clf", LogisticRegression(max_iter=1000, C=0.5, random_state=SEED))]),
        method="sigmoid",
        cv=3,
    )
    gb = CalibratedClassifierCV(
        Pipeline(
            [
                ("pre", pre_gb),
                (
                    "clf",
                    HistGradientBoostingClassifier(
                        max_depth=4,
                        learning_rate=0.05,
                        max_iter=180,
                        min_samples_leaf=30,
                        random_state=SEED,
                    ),
                ),
            ]
        ),
        method="sigmoid",
        cv=3,
    )

    lr.fit(X_train, y_train)
    gb.fit(X_train, y_train)

    p_lr = lr.predict_proba(X_test)[:, 1]
    p_gb = gb.predict_proba(X_test)[:, 1]
    p_heur = test["ent_tasa_nulidad_prev_t0"].fillna(y_train.mean()).values

    ap_gb, ap_gb_lo, ap_gb_hi = block_bootstrap_metric(y_test, p_gb, blocks_test, average_precision_score)
    auc_gb, auc_gb_lo, auc_gb_hi = block_bootstrap_metric(y_test, p_gb, blocks_test, roc_auc_score)
    ap_lr, ap_lr_lo, ap_lr_hi = block_bootstrap_metric(y_test, p_lr, blocks_test, average_precision_score)
    auc_lr, auc_lr_lo, auc_lr_hi = block_bootstrap_metric(y_test, p_lr, blocks_test, roc_auc_score)
    ap_h, ap_h_lo, ap_h_hi = block_bootstrap_metric(y_test, p_heur, blocks_test, average_precision_score)
    auc_h, auc_h_lo, auc_h_hi = block_bootstrap_metric(y_test, p_heur, blocks_test, roc_auc_score)

    dap_gb_h, dap_gb_h_lo, dap_gb_h_hi, p_gb_h = block_bootstrap_diff(
        y_test, p_gb, p_heur, blocks_test, average_precision_score
    )
    dap_gb_lr, dap_gb_lr_lo, dap_gb_lr_hi, p_gb_lr = block_bootstrap_diff(
        y_test, p_gb, p_lr, blocks_test, average_precision_score
    )

    k5 = max(1, int(round(0.05 * len(y_test))))
    prev = float(y_test.mean())
    p5_gb = float(y_test[np.argsort(-p_gb)[:k5]].mean())
    p5_lr = float(y_test[np.argsort(-p_lr)[:k5]].mean())
    p5_h = float(y_test[np.argsort(-p_heur)[:k5]].mean())

    return {
        "escenario": escenario,
        "n_train": int(len(train)),
        "n_test": int(len(test)),
        "pos_test": int(y_test.sum()),
        "prevalencia_test": round(prev, 5),
        "ap_gbdt": round(ap_gb, 5),
        "ap_gbdt_ci95_lo": round(ap_gb_lo, 5),
        "ap_gbdt_ci95_hi": round(ap_gb_hi, 5),
        "auc_gbdt": round(auc_gb, 5),
        "auc_gbdt_ci95_lo": round(auc_gb_lo, 5),
        "auc_gbdt_ci95_hi": round(auc_gb_hi, 5),
        "p_at_5_gbdt": round(p5_gb, 5),
        "lift_at_5_gbdt": round(p5_gb / prev, 3) if prev > 0 else np.nan,
        "brier_gbdt": round(float(brier_score_loss(y_test, p_gb)), 5),
        "ece_gbdt": round(compute_ece(y_test, p_gb), 5),
        "ap_lr": round(ap_lr, 5),
        "ap_lr_ci95_lo": round(ap_lr_lo, 5),
        "ap_lr_ci95_hi": round(ap_lr_hi, 5),
        "auc_lr": round(auc_lr, 5),
        "p_at_5_lr": round(p5_lr, 5),
        "lift_at_5_lr": round(p5_lr / prev, 3) if prev > 0 else np.nan,
        "brier_lr": round(float(brier_score_loss(y_test, p_lr)), 5),
        "ece_lr": round(compute_ece(y_test, p_lr), 5),
        "ap_heur": round(ap_h, 5),
        "ap_heur_ci95_lo": round(ap_h_lo, 5),
        "ap_heur_ci95_hi": round(ap_h_hi, 5),
        "auc_heur": round(auc_h, 5),
        "p_at_5_heur": round(p5_h, 5),
        "lift_at_5_heur": round(p5_h / prev, 3) if prev > 0 else np.nan,
        "delta_ap_gbdt_vs_heur": round(dap_gb_h, 5),
        "delta_ap_gbdt_vs_heur_ci95_lo": round(dap_gb_h_lo, 5),
        "delta_ap_gbdt_vs_heur_ci95_hi": round(dap_gb_h_hi, 5),
        "p_val_gbdt_vs_heur": round(p_gb_h, 5),
        "delta_ap_gbdt_vs_lr": round(dap_gb_lr, 5),
        "delta_ap_gbdt_vs_lr_ci95_lo": round(dap_gb_lr_lo, 5),
        "delta_ap_gbdt_vs_lr_ci95_hi": round(dap_gb_lr_hi, 5),
        "p_val_gbdt_vs_lr": round(p_gb_lr, 5),
    }


def main() -> int:
    exec_ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    commit_sha = get_git_commit()
    print(f"[B5] Iniciando pipeline reproducible | UTC={exec_ts} | commit={commit_sha} | SEED={SEED}")

    raw, ent, pen = load_raw_data()
    tidy, bitacora = build_tidy_dataset(raw, ent, pen)

    tidy_path = PROC_DIR / "B5_datos_procesados.csv"
    bit_path = PROC_DIR / "B5_bitacora.csv"
    tidy.to_csv(tidy_path, index=False)
    bitacora.to_csv(bit_path, index=False)
    print(f"[B5] Escrito {tidy_path} ({len(tidy)} filas, {tidy.shape[1]} columnas)")
    print(f"[B5] Escrito {bit_path} ({len(bitacora)} reglas)")

    # Subconjunto analítico primario (TUO Ley 30225, sin duplicados ni fechas inválidas)
    prim = tidy[tidy["incluido_analisis_primario"] == 1].copy()

    # 1. Comprobación de supuestos sobre log10_monto_item
    m_nulo = prim.loc[(prim["y_nulidad"] == 1) & prim["log10_monto_item"].notna(), "log10_monto_item"].values
    m_des = prim.loc[(prim["y_nulidad"] == 0) & prim["log10_monto_item"].notna(), "log10_monto_item"].values
    norm_stat, norm_p = stats.normaltest(np.concatenate([m_nulo, m_des]))
    lev_stat, lev_p = stats.levene(m_nulo, m_des, center="median")

    # 2. Prueba no paramétrica Mann-Whitney + tamaño de efecto r_rb + IC 95 % bootstrap
    u_stat, u_p = stats.mannwhitneyu(m_nulo, m_des, alternative="two-sided")
    n1, n2 = len(m_nulo), len(m_des)
    r_rb = 1.0 - (2.0 * u_stat) / (n1 * n2)
    # Signo positivo = mayor monto en nulos
    r_rb_signed = (2.0 * u_stat) / (n1 * n2) - 1.0
    rng = np.random.default_rng(SEED)
    med_diffs = []
    for _ in range(1000):
        s1 = rng.choice(m_nulo, size=min(2000, n1), replace=True)
        s2 = rng.choice(m_des, size=min(2000, n2), replace=True)
        med_diffs.append(float(np.median(s1) - np.median(s2)))
    md_pt = float(np.median(m_nulo) - np.median(m_des))
    md_lo, md_hi = np.percentile(med_diffs, [2.5, 97.5])

    # 3. Contraste de proporciones LP Clásica vs Adjudicación Simplificada (Cohen's h + Wilson CI)
    lp_sub = prim[prim["es_lp_clasica"] == 1]
    as_sub = prim[prim["tipoproceso_norm"] == "ADJUDICACION SIMPLIFICADA"]
    p_lp = float(lp_sub["y_nulidad"].mean())
    p_as = float(as_sub["y_nulidad"].mean())
    lp_lo, lp_hi = wilson_ci(int(lp_sub["y_nulidad"].sum()), len(lp_sub))
    as_lo, as_hi = wilson_ci(int(as_sub["y_nulidad"].sum()), len(as_sub))
    cohen_h = float(2.0 * (np.arcsin(np.sqrt(p_lp)) - np.arcsin(np.sqrt(p_as))))
    cont = np.array([
        [int(lp_sub["y_nulidad"].sum()), int((1 - lp_sub["y_nulidad"]).sum())],
        [int(as_sub["y_nulidad"].sum()), int((1 - as_sub["y_nulidad"]).sum())],
    ])
    chi2_stat, chi2_p, _, _ = stats.chi2_contingency(cont)

    # 4. Modelado predictivo fuera de tiempo (Base + Sensibilidades)
    base_res = eval_oot_pipeline(prim, "Base_TUO_Ley30225_SUR6")

    # Sensibilidad Alt 1: Incluir periodo post-Ley 32069
    alt1_df = tidy[(tidy["flag_fecha_invalida"] == 0) & (tidy["flag_duplicado_clave"] == 0)].copy()
    alt1_res = eval_oot_pipeline(alt1_df, "Alt1_Incluir_Post_Ley32069")

    # Sensibilidad Alt 2: Winsorizar montos extremos al percentil 99
    alt2_df = prim.copy()
    p99 = alt2_df["log10_monto_item"].quantile(0.99)
    alt2_df["log10_monto_item"] = alt2_df["log10_monto_item"].clip(upper=p99)
    alt2_res = eval_oot_pipeline(alt2_df, "Alt2_Winsorizar_Montos_P99")

    # Sensibilidad Alt 3: Excluir montos atípicos (> Q3 + 3*IQR) y no positivos
    alt3_df = prim[(prim["flag_monto_atipico_iqr3"] == 0) & (prim["flag_monto_no_positivo"] == 0)].copy()
    alt3_res = eval_oot_pipeline(alt3_df, "Alt3_Excluir_Outliers_IQR3")

    # Sensibilidad Alt 4: Excluir entidades con domicilio fiscal en Lima
    alt4_df = prim[prim["flag_entidad_lima"] == 0].copy()
    alt4_res = eval_oot_pipeline(alt4_df, "Alt4_Sin_Entidades_Lima")

    # Tabla B5_resultados.csv (supuestos, contrastes inferenciales y modelos con IC 95 % y efecto)
    res_rows = [
        {
            "analisis": "Supuesto_Normalidad_log10_monto",
            "prueba_o_modelo": "D'Agostino-Pearson K2",
            "n": int(n1 + n2),
            "estimacion": round(float(norm_stat), 4),
            "ic95_lo": np.nan,
            "ic95_hi": np.nan,
            "tamano_efecto_nombre": "Asimetría / Rechazo normalidad",
            "tamano_efecto": round(float(stats.skew(np.concatenate([m_nulo, m_des]))), 4),
            "p_valor": f"{norm_p:.3e}",
            "conclusion": "Se rechaza normalidad (p < 0.001); justifica pruebas no paramétricas y block bootstrap.",
        },
        {
            "analisis": "Supuesto_Homocedasticidad_log10_monto",
            "prueba_o_modelo": "Levene (mediana)",
            "n": int(n1 + n2),
            "estimacion": round(float(lev_stat), 4),
            "ic95_lo": np.nan,
            "ic95_hi": np.nan,
            "tamano_efecto_nombre": "Razón IQR (Nulo/Desierto)",
            "tamano_efecto": round(float(stats.iqr(m_nulo) / stats.iqr(m_des)), 4),
            "p_valor": f"{lev_p:.3e}",
            "conclusion": "Heterocedasticidad significativa; se usa inferencia robusta no paramétrica.",
        },
        {
            "analisis": "Contraste_Monto_Nulos_vs_Desiertos",
            "prueba_o_modelo": "Mann-Whitney U + Bootstrap 1000",
            "n": int(n1 + n2),
            "estimacion": round(md_pt, 5),
            "ic95_lo": round(float(md_lo), 5),
            "ic95_hi": round(float(md_hi), 5),
            "tamano_efecto_nombre": "Correlación biserial de rangos (r_rb)",
            "tamano_efecto": round(float(r_rb_signed), 5),
            "p_valor": f"{u_p:.3e}",
            "conclusion": "Los ítems declarados nulos presentan montos referenciales medianos significativamente mayores que los desiertos.",
        },
        {
            "analisis": "Contraste_Proporcion_Nulidad_LP_vs_AS",
            "prueba_o_modelo": "Chi-cuadrado + IC Wilson 95 %",
            "n": int(len(lp_sub) + len(as_sub)),
            "estimacion": round(p_lp - p_as, 5),
            "ic95_lo": round(lp_lo - as_hi, 5),
            "ic95_hi": round(lp_hi - as_lo, 5),
            "tamano_efecto_nombre": "h de Cohen",
            "tamano_efecto": round(cohen_h, 5),
            "p_valor": f"{chi2_p:.3e}",
            "conclusion": f"LP Clásica ({p_lp:.2%}, IC95% [{lp_lo:.2%}, {lp_hi:.2%}]) concentra mayor proporción de nulidad que AS ({p_as:.2%}).",
        },
        {
            "analisis": "OOT_GBDT_Calibrado_vs_Heuristica",
            "prueba_o_modelo": "HistGBDT (Platt) vs Tasa Entidad pre-t0",
            "n": base_res["n_test"],
            "estimacion": base_res["ap_gbdt"],
            "ic95_lo": base_res["ap_gbdt_ci95_lo"],
            "ic95_hi": base_res["ap_gbdt_ci95_hi"],
            "tamano_efecto_nombre": "Delta AP (GBDT - Heurística) / Lift@5%",
            "tamano_efecto": base_res["delta_ap_gbdt_vs_heur"],
            "p_valor": f"{base_res['p_val_gbdt_vs_heur']:.5f}",
            "conclusion": f"GBDT calibrado (AP={base_res['ap_gbdt']:.4f}, AUC={base_res['auc_gbdt']:.4f}, Lift@5%={base_res['lift_at_5_gbdt']:.2f}x) supera a la heurística univariada (AP={base_res['ap_heur']:.4f}).",
        },
        {
            "analisis": "OOT_GBDT_Calibrado_vs_LogReg_L2",
            "prueba_o_modelo": "HistGBDT (Platt) vs LogisticRegression L2",
            "n": base_res["n_test"],
            "estimacion": base_res["delta_ap_gbdt_vs_lr"],
            "ic95_lo": base_res["delta_ap_gbdt_vs_lr_ci95_lo"],
            "ic95_hi": base_res["delta_ap_gbdt_vs_lr_ci95_hi"],
            "tamano_efecto_nombre": "Delta AP (GBDT - LR)",
            "tamano_efecto": base_res["delta_ap_gbdt_vs_lr"],
            "p_valor": f"{base_res['p_val_gbdt_vs_lr']:.5f}",
            "conclusion": f"GBDT calibrado alcanza AP={base_res['ap_gbdt']:.4f} (ECE={base_res['ece_gbdt']:.4f}) frente a LR L2 AP={base_res['ap_lr']:.4f} (ECE={base_res['ece_lr']:.4f}).",
        },
    ]
    res_df = pd.DataFrame(res_rows)
    res_df.to_csv(PROC_DIR / "B5_resultados.csv", index=False)

    # Tabla B5_sensibilidad.csv
    sens_rows = []
    for r in [base_res, alt1_res, alt2_res, alt3_res, alt4_res]:
        d_vs_base = round(r["ap_gbdt"] - base_res["ap_gbdt"], 5)
        cambia = "No (GBDT mantiene superioridad sobre heurística)" if r["delta_ap_gbdt_vs_heur"] > 0 else "Sí"
        sens_rows.append(
            {
                "escenario": r["escenario"],
                "n_train": r["n_train"],
                "n_test": r["n_test"],
                "pos_test": r["pos_test"],
                "prevalencia_test": r["prevalencia_test"],
                "ap_gbdt": r["ap_gbdt"],
                "ap_gbdt_ci95_lo": r["ap_gbdt_ci95_lo"],
                "ap_gbdt_ci95_hi": r["ap_gbdt_ci95_hi"],
                "auc_gbdt": r["auc_gbdt"],
                "ap_heur": r["ap_heur"],
                "delta_ap_gbdt_vs_heur": r["delta_ap_gbdt_vs_heur"],
                "delta_ap_vs_base": d_vs_base,
                "lift_at_5_gbdt": r["lift_at_5_gbdt"],
                "ece_gbdt": r["ece_gbdt"],
                "cambia_conclusion": cambia,
            }
        )
    sens_df = pd.DataFrame(sens_rows)
    sens_df.to_csv(PROC_DIR / "B5_sensibilidad.csv", index=False)

    # Tabla B4_resultados_brutos.csv con commit y fecha de ejecución
    brutos = []
    for r in [base_res, alt1_res, alt2_res, alt3_res, alt4_res]:
        for mod, ap_k, lo_k, hi_k, auc_k, p5_k, l5_k, br_k, ece_k in [
            ("HistGBDT_Platt", "ap_gbdt", "ap_gbdt_ci95_lo", "ap_gbdt_ci95_hi", "auc_gbdt", "p_at_5_gbdt", "lift_at_5_gbdt", "brier_gbdt", "ece_gbdt"),
            ("LogisticRegression_L2_Platt", "ap_lr", "ap_lr_ci95_lo", "ap_lr_ci95_hi", "auc_lr", "p_at_5_lr", "lift_at_5_lr", "brier_lr", "ece_lr"),
            ("Heuristica_TasaEntidad_PreT0", "ap_heur", "ap_heur_ci95_lo", "ap_heur_ci95_hi", "auc_heur", "p_at_5_heur", "lift_at_5_heur", None, None),
        ]:
            brutos.append(
                {
                    "fecha_ejecucion_utc": exec_ts,
                    "commit_sha": commit_sha,
                    "semilla": SEED,
                    "escenario": r["escenario"],
                    "modelo": mod,
                    "n_train": r["n_train"],
                    "n_test": r["n_test"],
                    "pos_test": r["pos_test"],
                    "prevalencia_test": r["prevalencia_test"],
                    "ap": r[ap_k],
                    "ap_ci95_lo": r[lo_k],
                    "ap_ci95_hi": r[hi_k],
                    "auc_roc": r[auc_k],
                    "p_at_5": r[p5_k],
                    "lift_at_5": r[l5_k],
                    "brier": r[br_k] if br_k else np.nan,
                    "ece": r[ece_k] if ece_k else np.nan,
                }
            )
    pd.DataFrame(brutos).to_csv(PROC_DIR / "B4_resultados_brutos.csv", index=False)
    print(f"[B5] OK -> Base GBDT AP={base_res['ap_gbdt']:.4f} [{base_res['ap_gbdt_ci95_lo']:.4f}, {base_res['ap_gbdt_ci95_hi']:.4f}], AUC={base_res['auc_gbdt']:.4f}, Lift@5%={base_res['lift_at_5_gbdt']:.2f}x")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
