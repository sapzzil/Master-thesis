# -*- coding: utf-8 -*-
"""4장(v4.1) 그림: 결과를 캘리브레이션 오차(%p)로, 표기는 3장 기준(수익률 21일, Chronos-T5·Chronos-2·TimesFM·Moirai).
입력: 04_실험코드/results_v4_t5fix/tables, 04_실험코드/results_v4_post, figs/v4_width/L1_분해.csv
"""
import pathlib, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, koreanize_matplotlib  # noqa: F401
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

R = pathlib.Path(__file__).resolve().parents[2]
T = str(R / "04_실험코드/results_v4_t5fix/tables") + "/"
P = str(R / "04_실험코드/results_v4_post") + "/"
W = str(R / "05_논문작성/figs/v4_width") + "/"
F = str(R / "05_논문작성/figs/v4") + "/"
plt.rcParams.update({"figure.dpi": 150, "font.size": 10, "axes.unicode_minus": False})
NM = {"chronos_t5_base": "Chronos-T5", "chronos2": "Chronos-2", "timesfm25": "TimesFM", "moirai2": "Moirai", "rw": "RW", "garch_t": "GARCH-t", "oracle": "오라클 모형"}
TS = ["chronos_t5_base", "chronos2", "timesfm25", "moirai2"]
CONDS = [(21, "return"), (21, "price"), (252, "return"), (252, "price")]
KIND = {"return": "수익률", "price": "가격"}


def lab(m, L, k):
    if m == "oracle":
        return NM[m]
    if m in ("rw", "garch_t"):
        return f"{NM[m]} {L}일"
    return f"{NM[m]} {KIND[k]} {L}일"


t1 = pd.read_csv(T + "T1_synth_scenarios.csv")
t1["e"] = (t1["cov"] - .8) * 100
ROWS = [(m, L, k) for m in TS for L, k in CONDS] + [("rw", 21, "return"), ("rw", 252, "return"), ("garch_t", 252, "return"), ("oracle", 0, "-")]

# ---------- 그림 4-1: L1 오차(점)와 17개 시나리오의 범위(선) ----------
fig, ax = plt.subplots(figsize=(8.6, 7.4))
ax.axvspan(-2, 2, color="#eeeeee", zorder=0)
ax.axvline(0, color="#777", lw=.8, zorder=1)
for i, (m, L, k) in enumerate(ROWS):
    g = t1[(t1.model == m) & (t1.L == L) & (t1.input == k)]
    l1 = g[g.scenario == "L1"].e.iloc[0]
    y = len(ROWS) - 1 - i
    ax.plot([g.e.min(), g.e.max()], [y, y], color="#888", lw=3, solid_capstyle="butt", zorder=2)
    ax.plot(l1, y, "o", color="k", ms=6, zorder=3)
ax.set_yticks(range(len(ROWS)), [lab(*r) for r in ROWS][::-1])
for yb in (3.5, 7.5, 11.5, 15.5):
    pass
for b in (4, 8, 12, 16):
    ax.axhline(len(ROWS) - b - .5, color="#bbb", lw=.6, ls=":")
ax.set_xlabel("캘리브레이션 오차(%p)")
ax.set_xlim(-7, 10)
ax.legend(handles=[Line2D([], [], marker="o", color="k", ls="", ms=6, label="L1(특성 없음)"),
                   Line2D([], [], color="#888", lw=3, label="17개 시나리오의 최솟값~최댓값"),
                   Patch(fc="#eeeeee", label="실질 기준 ±2%p")], loc="lower right", frameon=False, fontsize=9)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(F + "fig4_1_L1오차와_시나리오범위.png"); plt.close()

# ---------- 그림 4-2: 분산 분해 ----------
b5 = pd.read_csv(P + "b5_variance_share.csv")
b5 = b5[b5.data.str.startswith("합성")]
fig, ax = plt.subplots(figsize=(8, 2.3))
cols = ["#4d4d4d", "#bdbdbd", "#f0f0f0"]; names = ["모델과 입력 조건", "금융 특성(시나리오)", "나머지"]
labels = ["TSFM 16개 실험 조건", "TimesFM 가격 252일 제외(15개)"]
for i, (_, r) in enumerate(b5.iloc[::-1].iterrows()):
    left = 0
    for j, (x, c) in enumerate(zip([r.share_cond, r.share_other, r.share_rest], cols)):
        ax.barh(i, x, left=left, color=c, height=.55, edgecolor="#666", lw=.6)
        if x > 4:
            ax.text(left + x / 2, i, f"{x:.0f}%", ha="center", va="center", fontsize=10, color="white" if j == 0 else "#222")
        left += x
ax.set_yticks([0, 1], labels[::-1]); ax.set_xlim(0, 100); ax.set_xlabel("캘리브레이션 오차의 변동 가운데 차지하는 비율(%)")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(handles=[Patch(fc=c, ec="#666", lw=.6) for c in cols], labels=names, ncol=3, loc="lower center", bbox_to_anchor=(.5, 1.0), frameon=False)
fig.tight_layout(); fig.savefig(F + "fig4_2_분산분해.png"); plt.close()

# ---------- 그림 4-3: L1 오차를 평균 폭·폭의 흔들림·중심 이동으로 나눔 ----------
d = pd.read_csv(W + "L1_분해.csv")
d = d.set_index(["m", "L", "k"]).loc[[r for r in ROWS if r[0] != "oracle"]].reset_index()
fig, ax = plt.subplots(figsize=(11, 4.6))
x = np.arange(len(d))
bp, bn = np.zeros(len(d)), np.zeros(len(d))
for col, c, nm in [("a", "#6baed6", "평균 폭"), ("b", "#fd8d3c", "폭의 흔들림"), ("c", "#9e9ac8", "중심의 이동")]:
    v = d[col].values; pos = np.where(v > 0, v, 0); neg = np.where(v < 0, v, 0)
    ax.bar(x, pos, bottom=bp, color=c, edgecolor="white", width=.7, label=nm)
    ax.bar(x, neg, bottom=bn, color=c, edgecolor="white", width=.7)
    bp += pos; bn += neg
ax.scatter(x, d.act, color="k", s=28, zorder=4, label="측정한 캘리브레이션 오차")
ax.axhline(0, color="k", lw=.8); ax.axhspan(-2, 2, color="#eeeeee", zorder=0)
for b in (4, 8, 12, 16):
    ax.axvline(b - .5, color="#999", ls=":", lw=.8)
ax.set_xticks(x, [lab(m, L, k) for m, L, k in zip(d.m, d.L, d.k)], rotation=55, ha="right", fontsize=9)
ax.set_ylabel("캘리브레이션 오차(%p)"); ax.set_ylim(-9, 12)
ax.legend(loc="upper left", fontsize=9, frameon=False, ncol=2)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(F + "fig4_3_L1오차_분해.png"); plt.close()

# ---------- 그림 4-4: 특성 강도에 따른 오차 변화(L1 대비) ----------
AX = [("CL", "군집"), ("TL", "꼬리"), ("RF", "전환 빈도"), ("RS", "전환 크기")]
STY = {(21, "return"): ("#2166ac", "--"), (21, "price"): ("#d6604d", "--"), (252, "return"): ("#2166ac", "-"), (252, "price"): ("#d6604d", "-")}
nu = {"L1": np.inf, "L2": 11.28, "L3": 7.64, "L4": 4.39, "L5": 3.56}
from scipy import stats
theo = []
for lv in ["L1", "L2", "L3", "L4", "L5"]:
    v = nu[lv]
    if np.isinf(v):
        theo.append(0.0); continue
    q = stats.norm.ppf(.9) * np.sqrt(v / (v - 2))       # 분산이 같은 정규분포 구간의 끝을 표준 t 단위로
    theo.append((2 * stats.t.cdf(q, v) - 1 - .8) * 100)
rows = TS + ["base"]
fig, axs = plt.subplots(len(rows), 4, figsize=(11, 12), sharex=True, sharey=True)
lv = ["L1", "L2", "L3", "L4", "L5"]
for r, m in enumerate(rows):
    for c, (code, nm) in enumerate(AX):
        ax = axs[r, c]
        ax.axhspan(-2, 2, color="#eeeeee", zorder=0); ax.axhline(0, color="#999", lw=.6)
        sel = [(m, L, k) for L, k in CONDS] if m != "base" else [("rw", 21, "return"), ("rw", 252, "return"), ("garch_t", 252, "return")]
        for mm, L, k in sel:
            g = t1[(t1.model == mm) & (t1.L == L) & (t1.input == k)].set_index("scenario").e
            base = g["L1"]
            y = [0] + [g[f"{code}_{l}"] - base for l in lv[1:]]
            if m == "base":
                colr, ls = ("k", "--" if L == 21 else "-") if mm == "rw" else ("#7b3294", "-")
            else:
                colr, ls = STY[(L, k)]
            ax.plot(range(5), y, color=colr, ls=ls, lw=1.6, marker="o", ms=3)
        if m == "base" and code == "TL":
            ax.plot(range(5), theo, color="#e08214", ls=":", lw=2)
        if r == 0:
            ax.set_title(nm, fontsize=11)
        if c == 0:
            ax.set_ylabel(("RW·GARCH-t" if m == "base" else NM[m]) + "\n오차 변화(%p)")
        ax.set_xticks(range(5), lv)
fig.legend(handles=[Line2D([], [], color="#2166ac", ls="-", lw=1.6, label="수익률 252일"), Line2D([], [], color="#2166ac", ls="--", lw=1.6, label="수익률 21일"),
                    Line2D([], [], color="#d6604d", ls="-", lw=1.6, label="가격 252일"), Line2D([], [], color="#d6604d", ls="--", lw=1.6, label="가격 21일"),
                    Line2D([], [], color="k", ls="-", lw=1.6, label="RW 252일"), Line2D([], [], color="k", ls="--", lw=1.6, label="RW 21일"),
                    Line2D([], [], color="#7b3294", lw=1.6, label="GARCH-t 252일"), Line2D([], [], color="#e08214", ls=":", lw=2, label="정규분포 구간의 이론값"),
                    Patch(fc="#eeeeee", label="실질 기준 ±2%p")],
           loc="lower center", ncol=5, frameon=False, fontsize=9, bbox_to_anchor=(.5, -.005))
fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(F + "fig4_4_강도별_오차변화.png"); plt.close()
print("theory", np.round(theo, 2))
