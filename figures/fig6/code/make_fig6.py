"""Fig6: GSE303070 sample-level validation, inferred-label audit and technical confounding.
Inputs: ../../../gse303070_{pseudobulk_de,celllevel_audit,batch_effect}.xlsx
Output: ../output/fig6.{pdf,png} (300 dpi, white background, Okabe-Ito color-blind-safe palette)
"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.facecolor": "white",
                     "figure.facecolor": "white", "savefig.facecolor": "white", "axes.linewidth": 0.8,
                     "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.labelsize": 9})
BLUE, ORANGE, VERM, GREEN, PURPLE, GRAY = "#0072B2", "#E69F00", "#D55E00", "#009E73", "#CC79A7", "#999999"
B = "../../../"

de = pd.read_excel(B + "gse303070_pseudobulk_de.xlsx", sheet_name="DE_true_gold")
aud = pd.read_excel(B + "gse303070_celllevel_audit.xlsx", sheet_name="sample_level_audit")
eta = pd.read_excel(B + "gse303070_batch_effect.xlsx", sheet_name="eta2_variance")
within = pd.read_excel(B + "gse303070_batch_effect.xlsx", sheet_name="within_slide_TN")

fig, axes = plt.subplots(2, 2, figsize=(12, 8.6))
ax1, ax2, ax3, ax4 = axes.ravel()

# A. True-gold pseudobulk DE volcano (real data, no bar chart)
ax1.scatter(de.lfc_true, -np.log10(np.maximum(de.q_true, 1e-12)), s=8,
            color="#BDBDBD", edgecolors="none", alpha=0.7)
sig = de[(de.q_true < 0.05) & (de.lfc_true.abs() > 1)]
ax1.scatter(sig.lfc_true, -np.log10(np.maximum(sig.q_true, 1e-12)), s=18,
            color=BLUE, edgecolors="white", linewidths=0.3, zorder=3)
for g in ["PIGR", "IGHA1", "JCHAIN", "IGKC", "TPT1"]:
    r = de[de.Gene == g]
    if len(r):
        r = r.iloc[0]
        ax1.annotate(g, (r.lfc_true, -np.log10(max(r.q_true, 1e-12))), fontsize=7,
                     xytext=(4, 4), textcoords="offset points", color="#222222")
ax1.axvline(0, color=GRAY, lw=0.6, ls="--")
ax1.axhline(-np.log10(0.05), color=VERM, lw=0.7, ls=":")
ax1.set_xlabel("log2 fold change (T vs N, log2 CPM+1)")
ax1.set_ylabel("−log10 FDR q")
ax1.set_title("A  Sample-level true-gold pseudobulk DE (15 T vs 8 N)", fontsize=9, loc="left")
ax1.grid(alpha=0.15)

# B. lfc/t decoupling scatter (isomorphic to Visium Fig2)
a = aud.dropna(subset=["lfc_ratio", "t_ratio"]).copy()
colors = {"PIGR_low_in_Epi": BLUE, "PIGR_low_all_cells": ORANGE,
          "marker_epi_core": GREEN, "marker_epi_broad": PURPLE, "deconv_like": VERM}
for _, r in a.iterrows():
    ax2.scatter(r.lfc_ratio, r.t_ratio, s=90, color=colors.get(r.method, BLUE),
                edgecolors="white", linewidths=0.6, zorder=3)
    ax2.annotate(r.method.replace("_", " "), (r.lfc_ratio, r.t_ratio), fontsize=6.5,
                 xytext=(5, 5), textcoords="offset points")
ax2.axhline(1, color=GRAY, lw=0.7, ls="--"); ax2.axvline(1, color=GRAY, lw=0.7, ls="--")
ax2.set_xlabel("Inferred / true mean |log2FC| ratio")
ax2.set_ylabel("Inferred / true mean |t| ratio")
ax2.set_title("B  Effect-size vs significance decoupling (sample level)", fontsize=9, loc="left")
ax2.text(0.03, 0.96, "4/5 strategies attenuate;\n1/5 inflates log2FC only",
         transform=ax2.transAxes, va="top", fontsize=7, color="#444444",
         bbox=dict(boxstyle="round,pad=0.25", facecolor="#F7F9FC", edgecolor="#DCE3EC"))
ax2.grid(alpha=0.15)

# C. Within-slide T/N PanCK slope plot (direction reversal)
w = within.sort_values("Slide")
for _, r in w.iterrows():
    col = BLUE if r.Panel == "V1" else ORANGE
    ax3.plot(["T", "N"], [r.T_median, r.N_median], "-o", color=col, lw=1.4, ms=5,
             alpha=0.85, zorder=3)
    if r.Panel == "V1":
        ax3.annotate(f"S{int(r.Slide)}", (1, r.N_median), fontsize=6.5, xytext=(6, -8),
                     textcoords="offset points", color=col)
    else:
        ax3.annotate(f"S{int(r.Slide)}", (0, r.T_median), fontsize=6.5, xytext=(-18, 2),
                     textcoords="offset points", color=col)
ax3.set_yscale("log")
ax3.set_ylim(80, 9500)
ax3.set_xticks([0, 1]); ax3.set_xticklabels(["Tumour", "Normal"])
ax3.set_ylabel("Epi Mean.PanCK median (log scale)")
ax3.set_title("C  Within-slide T/N PanCK direction reverses by slide", fontsize=9, loc="left")
ax3.legend(handles=[Line2D([0], [0], color=BLUE, lw=1.5, marker="o", label="V1 (slides 1-5)"),
                    Line2D([0], [0], color=ORANGE, lw=1.5, marker="o", label="V2 (slides 6-9)")],
           loc="lower right", fontsize=7, frameon=False)
ax3.grid(alpha=0.15, axis="y")

# D. eta2 horizontal dot ranking (<=8 features)
e = eta.sort_values("eta2_log1p_PanCK")
y = np.arange(len(e))
for yi, (_, r) in enumerate(e.iterrows()):
    col = VERM if r.factor == "Sample_type" else BLUE
    ax4.plot([0, r.eta2_log1p_PanCK], [yi, yi], color=col, lw=2.2, alpha=0.75, zorder=2)
    ax4.scatter(r.eta2_log1p_PanCK, yi, s=55, color=col, edgecolors="white", linewidths=0.5, zorder=3)
    ax4.text(r.eta2_log1p_PanCK + 0.015, yi, f"{r.eta2_log1p_PanCK:.3f}", va="center", fontsize=7)
ax4.set_yticks(y); ax4.set_yticklabels(e.factor, fontsize=8)
ax4.set_xlim(0, 0.94)
ax4.set_xlabel("η² of log1p(Mean.PanCK) in epithelial cells")
ax4.set_title("D  Slide/sample batch dominates PanCK over T/N", fontsize=9, loc="left")
ax4.grid(alpha=0.15, axis="x")

plt.tight_layout(pad=1.2)
for ext in ["pdf", "png"]:
    fig.savefig(f"../output/fig6.{ext}", dpi=300, bbox_inches="tight")
print("saved fig6.pdf / fig6.png")
