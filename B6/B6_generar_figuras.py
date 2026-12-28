#!/usr/bin/env python3
"""Bloque 6 (SIS233): Generación reproducible de B6_fig1.png y B6_fig2.png
a partir de datos/procesados/B5_*.csv y B4_resultados_brutos.csv (300 DPI).
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent
PROC_DIR = REPO_ROOT / "datos" / "procesados"
FIG_DIR = REPO_ROOT / "figuras"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Paleta accesible Okabe-Ito
NAVY = "#1E2761"
BLUE = "#0072B2"
ORANGE = "#D55E00"
TEAL = "#009E73"
GRAY = "#6B7280"

plt.rcParams.update(
    {
        "font.family": "DejaVu Serif",
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.labelsize": 9.5,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.fontsize": 8.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 300,
    }
)


def make_fig1(brutos: pd.DataFrame, sens: pd.DataFrame) -> None:
    base = brutos[brutos["escenario"] == "Base_TUO_Ley30225_SUR6"].copy()
    order = ["Heuristica_TasaEntidad_PreT0", "LogisticRegression_L2_Platt", "HistGBDT_Platt"]
    labels = ["Heurística\n(Tasa entidad pre-$t_0$)", "Regresión Logística\nL2 (Platt)", "HistGBDT\nCalibrado (Platt)"]
    colors = [GRAY, ORANGE, NAVY]

    base = base.set_index("modelo").loc[order].reset_index()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.4), constrained_layout=True)

    # Panel A: Comparación principal con IC 95 % por bloques mensuales
    x = np.arange(len(base))
    ap_vals = base["ap"].values
    err_lo = np.maximum(0.0, ap_vals - base["ap_ci95_lo"].values)
    err_hi = np.maximum(0.0, base["ap_ci95_hi"].values - ap_vals)

    bars = ax1.bar(
        x,
        ap_vals,
        width=0.52,
        color=colors,
        alpha=0.90,
        edgecolor="#111827",
        linewidth=0.7,
        yerr=[err_lo, err_hi],
        capsize=5,
        error_kw={"elinewidth": 1.2, "ecolor": "#111827"},
    )
    prev = float(base["prevalencia_test"].iloc[0])
    ax1.axhline(prev, color="#B91C1C", linestyle="--", linewidth=1.1, label=f"Azar / tasa base ({prev:.3f})")
    for rect, val, hi, lift in zip(bars, ap_vals, base["ap_ci95_hi"].values, base["lift_at_5"].values):
        ax1.text(
            rect.get_x() + rect.get_width() / 2.0,
            hi + 0.015,
            f"AP = {val:.3f}\n(Lift@5%: {lift:.2f}×)",
            ha="center",
            va="bottom",
            fontsize=8.0,
            fontweight="bold",
            color="#111827",
        )
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.set_ylabel("Precisión Promedio — AP (escala 0 a 1)")
    ax1.set_ylim(0, min(1.0, float(base["ap_ci95_hi"].max()) + 0.14))
    ax1.set_title("A) Comparación principal fuera de tiempo (TUO Ley N.° 30225)")
    ax1.legend(loc="upper left", frameon=False)
    ax1.grid(axis="y", linestyle=":", alpha=0.45)

    # Panel B: Sensibilidad multi-escenario (AP e IC 95 % para HistGBDT vs Heurística)
    y_pos = np.arange(len(sens))
    s_labels = [
        "Base (TUO Ley 30225)",
        "Alt 1: + Post-Ley 32069",
        "Alt 2: Winsorización P99",
        "Alt 3: Sin outliers IQR×3",
        "Alt 4: Sin entidades Lima",
    ]
    ax2.errorbar(
        sens["ap_gbdt"],
        y_pos,
        xerr=[
            np.maximum(0.0, sens["ap_gbdt"] - sens["ap_gbdt_ci95_lo"]),
            np.maximum(0.0, sens["ap_gbdt_ci95_hi"] - sens["ap_gbdt"]),
        ],
        fmt="o",
        color=NAVY,
        ecolor=NAVY,
        elinewidth=1.4,
        capsize=4,
        markersize=6.5,
        label="HistGBDT calibrado (IC 95 %)",
    )
    ax2.scatter(
        sens["ap_heur"],
        y_pos,
        marker="s",
        color=ORANGE,
        s=42,
        zorder=4,
        label="Heurística tasa entidad",
    )
    ax2.axvline(float(sens["ap_gbdt"].iloc[0]), color=NAVY, linestyle=":", linewidth=1.0, alpha=0.6)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(s_labels)
    ax2.set_ylim(-0.55, len(sens) - 0.15)
    ax2.invert_yaxis()
    ax2.set_xlabel("Precisión Promedio — AP (escala 0 a 1)")
    ax2.set_title("B) Estabilidad de AP ante decisiones de depuración")
    ax2.legend(loc="upper left", bbox_to_anchor=(0.0, -0.18), ncol=2, frameon=False)
    ax2.grid(axis="x", linestyle=":", alpha=0.45)

    fig.suptitle(
        "Comparación principal de detección temprana de nulidad con IC 95 % (SUR-6, validación fuera de tiempo)",
        fontsize=11.0,
        fontweight="bold",
        color=NAVY,
    )
    fig.text(
        0.5,
        -0.025,
        "Fuente: datos/procesados/B4_resultados_brutos.csv y B5_sensibilidad.csv (generados desde datos/crudos/) · Script: B6_generar_figuras.py",
        ha="center",
        fontsize=7.8,
        color="#374151",
        style="italic",
    )
    fig.savefig(FIG_DIR / "B6_fig1.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig2(tidy: pd.DataFrame) -> None:
    prim = tidy[tidy["incluido_analisis_primario"] == 1].copy()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.4), constrained_layout=True)

    # Panel A: Distribución de montos referenciales en log10(PEN) por estado (Nulo vs Desierto) y atípicos marcados
    m_des = prim.loc[(prim["y_nulidad"] == 0) & prim["log10_monto_item"].notna(), "log10_monto_item"]
    m_nul = prim.loc[(prim["y_nulidad"] == 1) & prim["log10_monto_item"].notna(), "log10_monto_item"]
    umbral_log = float(
        prim.loc[prim["flag_monto_atipico_iqr3"] == 1, "log10_monto_item"].min()
    ) if (prim["flag_monto_atipico_iqr3"] == 1).any() else np.nan

    bins = np.linspace(4.2, 8.5, 35)
    ax1.hist(m_des, bins=bins, density=True, alpha=0.55, color=BLUE, edgecolor="white", label=f"Desierto (n={len(m_des):,})")
    ax1.hist(m_nul, bins=bins, density=True, alpha=0.55, color=ORANGE, edgecolor="white", label=f"Nulo (n={len(m_nul):,})")
    ax1.axvline(m_des.median(), color=BLUE, linestyle="--", linewidth=1.3, label=f"Mediana Desierto: $10^{{{m_des.median():.2f}}}$ PEN")
    ax1.axvline(m_nul.median(), color=ORANGE, linestyle="-.", linewidth=1.3, label=f"Mediana Nulo: $10^{{{m_nul.median():.2f}}}$ PEN")
    if not np.isnan(umbral_log):
        ax1.axvline(umbral_log, color="#111827", linestyle=":", linewidth=1.2, label=f"Umbral atípico IQR×3 ($10^{{{umbral_log:.2f}}}$)")
    ax1.set_xlim(4.2, 8.5)
    ax1.set_xlabel("Monto referencial del ítem [log10(Soles PEN)]")
    ax1.set_ylabel("Densidad de probabilidad")
    ax1.set_title("A) Distribución de montos y umbral de atípicos marcados")
    ax1.legend(loc="upper right", fontsize=7.6, frameon=True, facecolor="white", framealpha=0.92, edgecolor="none")
    ax1.grid(axis="y", linestyle=":", alpha=0.45)

    # Panel B: Distribución territorial SUR-6 (proporción de nulidad y volumen por departamento)
    dep = (
        prim.groupby("departamento_item_norm")
        .agg(n=("y_nulidad", "count"), nulos=("y_nulidad", "sum"))
        .assign(pct=lambda d: 100.0 * d["nulos"] / d["n"])
        .sort_values("pct", ascending=True)
    )
    y_pos = np.arange(len(dep))
    bars = ax2.barh(y_pos, dep["pct"], color=TEAL, alpha=0.88, edgecolor="#111827", linewidth=0.7)
    for rect, pct, n_tot in zip(bars, dep["pct"], dep["n"]):
        ax2.text(
            pct + 0.6,
            rect.get_y() + rect.get_height() / 2.0,
            f"{pct:.1f} % (n={n_tot:,})",
            va="center",
            ha="left",
            fontsize=8.0,
            color="#111827",
        )
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(dep.index)
    ax2.set_xlabel("Proporción de ítems nulos en registros fallidos [%]")
    ax2.set_xlim(0, float(dep["pct"].max()) + 14.0)
    ax2.set_title("B) Distribución territorial SUR-6 (TUO Ley N.° 30225)")
    ax2.grid(axis="x", linestyle=":", alpha=0.45)

    fig.suptitle(
        "Distribución empírica de montos referenciales y concentración territorial de nulidades en SUR-6 (2023–2025)",
        fontsize=11.0,
        fontweight="bold",
        color=NAVY,
    )
    fig.text(
        0.5,
        -0.025,
        "Fuente: datos/procesados/B5_datos_procesados.csv (desde CONOSCE_NULOS/DESIERTOS 2023–2025) · Script: B6_generar_figuras.py",
        ha="center",
        fontsize=7.8,
        color="#374151",
        style="italic",
    )
    fig.savefig(FIG_DIR / "B6_fig2.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    brutos = pd.read_csv(PROC_DIR / "B4_resultados_brutos.csv")
    sens = pd.read_csv(PROC_DIR / "B5_sensibilidad.csv")
    tidy = pd.read_csv(PROC_DIR / "B5_datos_procesados.csv", low_memory=False)
    make_fig1(brutos, sens)
    make_fig2(tidy)
    print(f"[B6] Generadas figuras: {FIG_DIR / 'B6_fig1.png'} y {FIG_DIR / 'B6_fig2.png'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
