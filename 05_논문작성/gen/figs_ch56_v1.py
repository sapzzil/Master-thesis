# -*- coding: utf-8 -*-
"""5·6장(v4.1) 그림: 캘리브레이션 오차(%p), 3장 표기(수익률 21일, Chronos-T5·Chronos-2·TimesFM·Moirai).
입력: 04_실험코드/results_v4_t5fix/tables
"""
import pathlib, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, koreanize_matplotlib  # noqa: F401
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

R = pathlib.Path(__file__).resolve().parents[2]
T = str(R / "04_실험코드/results_v4_t5fix/tables") + "/"
F = str(R / "05_논문작성/figs/v4") + "/"
plt.rcParams.update({"figure.dpi": 150, "font.size": 10, "axes.unicode_minus": False})
NM = {"chronos_t5_base": "Chronos-T5", "chronos2": "Chronos-2", "timesfm25": "TimesFM", "moirai2": "Moirai", "rw": "RW", "garch_t": "GARCH-t", "oracle": "오라클 모형"}
TS = ["chronos_t5_base", "chronos2", "timesfm25", "moirai2"]
CONDS = [(21, "return"), (21, "price"), (252, "return"), (252, "price")]
KIND = {"return": "수익률", "price": "가격"}
ROWS = [(m, L, k) for m in TS for L, k in CONDS] + [("rw", 21, "return"), ("rw", 252, "return"), ("garch_t", 252, "return")]
COL = {"chronos_t5_base": "#7f7f7f", "chronos2": "#1f77b4", "timesfm25": "#d62728", "moirai2": "#2ca02c", "rw": "#000000", "garch_t": "#7b3294"}


def lab(m, L, k):
    if m in ("rw", "garch_t"):
        return f"{NM[m]} {L}일"
    return f"{NM[m]} {KIND[k]} {L}일"


def clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


real = pd.read_csv(T + "T6_real_coverage_H5.csv")
real["e"] = (real["cov"] - .8) * 100
real["ce"] = (real["cal"] - .8) * 100
stock = pd.read_csv(T + "T6c_real_coverage_by_stock.csv")
syn = pd.read_csv(T + "T1_synth_scenarios.csv")
syn["e"] = (syn["cov"] - .8) * 100
cal = pd.read_csv(T + "T4_H5_synth.csv")
cal["ce"] = (cal["cal"] - .8) * 100

# ---------- 그림 5-1: 실제 10종목의 캘리브레이션 오차 ----------
fig, ax = plt.subplots(figsize=(8.6, 6.8))
ax.axvspan(-2, 2, color="#eeeeee", zorder=0); ax.axvline(0, color="#777", lw=.8)
for i, (m, L, k) in enumerate(ROWS):
    y = len(ROWS) - 1 - i
    st = stock[(stock.model == m) & (stock.L == L) & (stock.input == k)].iloc[0, 3:].astype(float)
    st = (st - .8) * 100 if st.max() < 1.5 else st - 80
    ax.plot([st.min(), st.max()], [y, y], color="#bbbbbb", lw=4, solid_capstyle="butt", zorder=1)
    g = real[(real.model == m) & (real.L == L) & (real.input == k)].set_index("panel")
    ax.plot(g.loc["US", "e"], y + .18, marker="^", color="#2166ac", ls="", ms=5, zorder=3)
    ax.plot(g.loc["KR", "e"], y - .18, marker="v", color="#d6604d", ls="", ms=5, zorder=3)
    ax.plot(g.loc["ALL", "e"], y, "o", color="k", ms=6, zorder=4)
ax.set_yticks(range(len(ROWS)), [lab(*r) for r in ROWS][::-1])
for b in (4, 8, 12, 16):
    ax.axhline(len(ROWS) - b - .5, color="#bbb", lw=.6, ls=":")
ax.set_xlabel("캘리브레이션 오차(%p)"); ax.set_xlim(-7, 10); clean(ax)
ax.legend(handles=[Line2D([], [], marker="o", color="k", ls="", ms=6, label="10종목 전체"),
                   Line2D([], [], marker="^", color="#2166ac", ls="", ms=5, label="미국 5종목"),
                   Line2D([], [], marker="v", color="#d6604d", ls="", ms=5, label="한국 5종목"),
                   Line2D([], [], color="#bbbbbb", lw=4, label="종목별 최솟값~최댓값"),
                   Patch(fc="#eeeeee", label="실질 기준(2%p) 안쪽")], loc="lower right", frameon=False, fontsize=9)
fig.tight_layout(); fig.savefig(F + "fig5_1_실제오차.png"); plt.close()

# ---------- 그림 5-2: 합성 L1과 실제 주식의 캘리브레이션 오차 ----------
fig, ax = plt.subplots(figsize=(6.4, 6.0))
lim = (-6, 9)
ax.fill_between(lim, [lim[0] - 2, lim[1] - 2], [lim[0] + 2, lim[1] + 2], color="#eeeeee", zorder=0)
ax.plot(lim, lim, color="#777", ls="--", lw=1)
mk = {(21, "return"): "o", (21, "price"): "s", (252, "return"): "^", (252, "price"): "D"}
for m, L, k in ROWS:
    x = syn[(syn.model == m) & (syn.L == L) & (syn.input == k) & (syn.scenario == "L1")].e.iloc[0]
    y = real[(real.model == m) & (real.L == L) & (real.input == k) & (real.panel == "ALL")].e.iloc[0]
    ax.plot(x, y, marker=mk[(L, k)], color=COL[m], ls="", ms=7, mec="white", mew=.6)
ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
ax.set_xlabel("합성 데이터 L1의 캘리브레이션 오차(%p)"); ax.set_ylabel("실제 10종목의 캘리브레이션 오차(%p)"); clean(ax)
h = [Line2D([], [], marker="o", color=COL[m], ls="", ms=7, label=NM[m]) for m in TS + ["rw", "garch_t"]]
h += [Line2D([], [], marker=mk[c], color="#555", ls="", ms=6, label=f"{KIND[c[1]]} {c[0]}일") for c in CONDS]
h += [Line2D([], [], color="#777", ls="--", label="두 값이 같은 선"), Patch(fc="#eeeeee", label="차이 2%p 안쪽")]
ax.legend(handles=h, loc="upper left", fontsize=8.5, frameon=False, ncol=2)
fig.tight_layout(); fig.savefig(F + "fig5_2_L1과_실제.png"); plt.close()

# ---------- 그림 5-3: RW 대비 분위수 손실 개선율 (H5) ----------
h5 = pd.read_csv(T + "T7_H6_real.csv")
fig, ax = plt.subplots(figsize=(8.6, 5.2))
rows16 = [(m, L, k) for m in TS for L, k in CONDS]
for i, (m, L, k) in enumerate(rows16):
    r = h5[(h5.model == m) & (h5.L == L) & (h5.input == k)].iloc[0]
    v = r.impr_vs_rw * 100
    sig = r.p_holm < .05
    y = len(rows16) - 1 - i
    ax.barh(y, v, color=COL[m] if sig else "white", edgecolor=COL[m], lw=1.2, height=.65)
ax.axvline(0, color="k", lw=.8); ax.axvspan(-2, 2, color="#eeeeee", zorder=0)
ax.set_yticks(range(16), [lab(*r) for r in rows16][::-1]); ax.set_xlabel("RW 대비 분위수 손실 개선율(%)"); clean(ax)
for b in (4, 8, 12):
    ax.axhline(16 - b - .5, color="#bbb", lw=.6, ls=":")
ax.legend(handles=[Patch(fc="#555", ec="#555", label="통계적으로 의미 있는 차이"), Patch(fc="white", ec="#555", label="의미 있는 차이 없음"),
                   Patch(fc="#eeeeee", label="실질 기준(2%) 안쪽")], loc="lower left", frameon=False, fontsize=9)
fig.tight_layout(); fig.savefig(F + "fig5_3_RW손실.png"); plt.close()

# ---------- 그림 6-1: 보정 전후 캘리브레이션 오차 ----------
fig, axs = plt.subplots(1, 2, figsize=(11, 6.8), sharey=True)
for ax, ttl in zip(axs, ["(가) 합성 데이터(17개 시나리오의 범위)", "(나) 실제 10종목"]):
    ax.axvspan(-2, 2, color="#eeeeee", zorder=0); ax.axvline(0, color="#777", lw=.8); ax.set_title(ttl, loc="left", fontsize=11)
    ax.set_xlabel("캘리브레이션 오차(%p)"); clean(ax)
    for b in (4, 8, 12, 16):
        ax.axhline(len(ROWS) - b - .5, color="#bbb", lw=.6, ls=":")
for i, (m, L, k) in enumerate(ROWS):
    y = len(ROWS) - 1 - i
    g = syn[(syn.model == m) & (syn.L == L) & (syn.input == k)].e
    c = cal[(cal.model == m) & (cal.L == L) & (cal.input == k)].ce
    axs[0].plot([g.min(), g.max()], [y + .15, y + .15], color="#9e9e9e", lw=4, solid_capstyle="butt")
    axs[0].plot([c.min(), c.max()], [y - .15, y - .15], color="k", lw=4, solid_capstyle="butt")
    r = real[(real.model == m) & (real.L == L) & (real.input == k) & (real.panel == "ALL")].iloc[0]
    axs[1].plot(r.e, y, "o", mfc="white", mec="k", ms=7)
    axs[1].plot(r.ce, y, "o", color="k", ms=7)
    axs[1].plot([(r.cal_lo90 - .8) * 100, (r.cal_hi90 - .8) * 100], [y, y], color="k", lw=1.2)
axs[0].set_yticks(range(len(ROWS)), [lab(*r) for r in ROWS][::-1])
axs[0].legend(handles=[Line2D([], [], color="#9e9e9e", lw=4, label="보정 전"), Line2D([], [], color="k", lw=4, label="보정 후"), Patch(fc="#eeeeee", label="-2~+2%p")],
              loc="lower right", frameon=False, fontsize=9)
axs[1].legend(handles=[Line2D([], [], marker="o", mfc="white", mec="k", ls="", ms=7, label="보정 전"), Line2D([], [], marker="o", color="k", ls="", ms=7, label="보정 후"),
                       Line2D([], [], color="k", lw=1.2, label="보정 후 90% 신뢰구간"), Patch(fc="#eeeeee", label="-2~+2%p")], loc="lower right", frameon=False, fontsize=9)
for ax in axs:
    ax.set_xlim(-7, 10)
fig.tight_layout(); fig.savefig(F + "fig6_1_보정전후_오차.png"); plt.close()
print("ok")
