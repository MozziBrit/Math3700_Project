# -*- coding: utf-8 -*-
"""Render the sparse-PCA objective as a crisp PNG (matplotlib mathtext)."""
import os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["mathtext.fontset"] = "dejavusans"
HERE = Path(__file__).resolve().parent
PROJ = Path(os.environ.get("MATH_PROJECT", HERE.parent))
FIG = HERE / "figures"
FIG.mkdir(parents=True, exist_ok=True)
FIG = str(FIG)


fig = plt.figure(figsize=(172 / 25.4, 30 / 25.4))
fig.text(0.5, 0.68,
         r"$\min_{A,B}\;\frac{1}{2}\,\|X-AB^{\top}\|_{F}^{2}\;+\;\alpha\,\|B\|_{1}$",
         ha="center", va="center", fontsize=21, color="#142430")
fig.text(0.5, 0.17,
         r"$\mathrm{subject\ to}\quad \|b_k\|_{2}=1$",
         ha="center", va="center", fontsize=11.5, color="#5A6B7A")
fig.savefig(FIG + r"\f_formula.png", dpi=500, facecolor="white")
plt.close(fig)
print("formula ok")
