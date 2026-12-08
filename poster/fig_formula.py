# -*- coding: utf-8 -*-
"""Render the sparse-PCA objective as a crisp PNG (matplotlib mathtext)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["mathtext.fontset"] = "dejavusans"
FIG = r"C:\Users\86189\Documents\deepseek-harness\default-workspace\poster_build\figs"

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
