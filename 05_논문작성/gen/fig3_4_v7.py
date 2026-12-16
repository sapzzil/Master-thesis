# -*- coding: utf-8 -*-
"""그림 3-4 v7(332차): figs_v6.py의 그림 3-4와 같은 데이터·계산, 소제목의 콜론 해설만 뺌. 사용: python3 gen/fig3_4_v7.py (05_논문작성에서) → figs/v7/"""
import sys, math, bisect, pathlib, importlib.util
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, FancyBboxPatch, Rectangle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import figstyle as S  # noqa: E402

S.apply()
R = pathlib.Path(__file__).resolve().parents[2]
T = R / "04_실험코드/results_v4_t5fix/tables"
P = R / "04_실험코드/results_v4_post"
SRC = R / "04_실험코드/src_v4"
sys.path.insert(0, str(SRC))
import config_v4 as C  # noqa: E402
spec = importlib.util.spec_from_file_location("gen", SRC / "01_generate_synthetic_v4.py")
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
S.OUT = pathlib.Path(__file__).resolve().parent.parent / "figs" / "v7"
# ---------------- 그림 3-4 합성 데이터의 특성별 강도 단계 ----------------
B, SEED = 200, 69
dd0 = G.base_draws(SEED)
sig = C.SIGMA * 100
L = C.LEVELS
t = np.arange(C.SIM_LEN - B)
cl_r, cl_o = G.gen_cluster(L["cluster_ab"]["L5"], dd0)
cl_sig = cl_o[B:, -1] / G.Z_Q[-1] * 100


def regime_sigma(par, dd):
    r_, o_, st = G.gen_regime(par, dd)
    dc, dt, k = par["dur_calm"], par["dur_turb"], par["vol_ratio"]
    pi_t = dt / (dc + dt); s_c = C.SIGMA / np.sqrt((1 - pi_t) + pi_t * k ** 2)
    return np.where(st == 1, k * s_c, s_c)[B:] * 100


fig = plt.figure(figsize=(S.W, 7.2))
gs = fig.add_gridspec(4, 1, height_ratios=[1, 1, 1.25, 1.25])
ax = fig.add_subplot(gs[0])
ax.axhline(sig, color=S.MID, lw=1.0, ls="--", label=f"L1({sig:.2f}%)")
ax.plot(t, cl_sig, color=S.INK, lw=.9, label="L5")
ax.set_ylim(0, max(9, cl_sig.max() * 1.1)); ax.set_xlim(0, t[-1]); ax.set_ylabel("일별 표준편차(%)"); ax.set_title("(가) 군집")
ax.legend(loc="upper right")
ax = fig.add_subplot(gs[1])
from scipy import stats as _st  # noqa: E402
nu5 = L["tail_nu"]["L5"]; sc5 = sig * np.sqrt((nu5 - 2) / nu5); thr = 3 * sig
xx = np.linspace(-12, 12, 1201)
ax.plot(xx, _st.norm.pdf(xx, 0, sig), color=S.MID, lw=1.1, ls="--", label="L1(정규분포)")
ax.plot(xx, _st.t.pdf(xx / sc5, nu5) / sc5, color=S.INK, lw=1.0, label=f"L5(t분포, 자유도 {nu5:.2f})")
ax.set_yscale("log"); ax.set_ylim(1e-5, 1); ax.set_xlim(-12, 12)
ax.set_yticks([1, 1e-2, 1e-4]); ax.set_yticklabels(["1", "0.01", "0.0001"]); ax.minorticks_off()
for v in (-thr, thr):
    ax.axvline(v, color=S.INK, lw=.7, ls=":")
ax.set_xlabel("로그수익률(%)"); ax.set_ylabel("밀도(로그 눈금)"); ax.set_title("(나) 두꺼운 꼬리")
ax.legend(loc="upper right")


def strip_pair(cell, k, ttl, last=False, levels=("L2", "L5")):
    sub = cell.subgridspec(2, 1)
    for rr, lv in enumerate(levels):
        ax = fig.add_subplot(sub[rr])
        y = regime_sigma(L[k][lv], dd0)
        ax.axhline(sig, color=S.MID, lw=1.0, ls="--")
        ax.plot(t, y, color=S.INK, lw=.9, drawstyle="steps-post")
        ax.set_ylim(0, 6.6); ax.set_yticks([0, 2, 4, 6]); ax.set_xlim(0, t[-1])
        ax.text(.01, .95, lv, transform=ax.transAxes, ha="left", va="top", fontsize=S.FS_SMALL, color=S.INK, bbox=dict(fc="white", ec="none", pad=1))
        if rr == 0:
            ax.set_title(ttl); ax.tick_params(labelbottom=False)
        elif last:
            ax.set_xlabel("날짜(일)")
        if rr == 0:
            ax.set_ylabel("일별 표준편차(%)"); ax.yaxis.set_label_coords(-.075, -.08)


strip_pair(gs[2], "regime_freq", "(다) 국면 전환 빈도", levels=("L4", "L5"))
strip_pair(gs[3], "regime_size", "(라) 국면 전환 크기", last=True)
fig.align_ylabels()
S.save(fig, "fig3_4_합성특성.png")
