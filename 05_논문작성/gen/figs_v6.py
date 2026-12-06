# -*- coding: utf-8 -*-
"""본문 그림 10개를 공통 서식(figstyle.py)으로 다시 그림(299차). 데이터와 계산은 v5 그림(figs_ch2_v58, figs_ch3_v5,
figs_ch45_v5, figs_ch456_v5)과 같고, 폭(본문 폭 5.5in), 글꼴, 글자 크기, 색, 테두리만 통일했다.
사용: python3 gen/figs_v6.py <us_yf_AAPL.parquet>   (05_논문작성에서) → figs/v6/
"""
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

NM = {"chronos_t5_base": "Chronos-T5", "chronos2": "Chronos-2", "timesfm25": "TimesFM", "moirai2": "Moirai", "rw": "RW", "garch_t": "GARCH-t", "oracle": "오라클 모형"}
TS = ["chronos_t5_base", "chronos2", "timesfm25", "moirai2"]
CONDS = [(21, "return"), (21, "price"), (252, "return"), (252, "price")]
KIND = {"return": "수익률", "price": "가격"}
ROWS = [(m, L, k) for m in TS for L, k in CONDS] + [("rw", 21, "return"), ("rw", 252, "return"), ("garch_t", 252, "return")]
XLIM = (-7, 10)


def lab(m, L, k):
    if m == "oracle":
        return NM[m]
    if m in ("rw", "garch_t"):
        return f"{NM[m]} {L}일"
    return f"{NM[m]} {KIND[k]} {L}일"


def cond_axes(ax, rows):
    """조건별 오차 그림의 공통 틀: 허용 범위 띠, 0선, 모델 사이 점선, x축."""
    ax.axvspan(-2, 2, color=S.OKBAND, zorder=0, lw=0)
    ax.axvline(0, color=S.MID, lw=.7, zorder=1)
    for b in (4, 8, 12, 16):
        ax.axhline(len(rows) - b - .5, color="#bbbbbb", lw=.5, ls=":")
    ax.set_xlim(XLIM); ax.set_ylim(-.7, len(rows) - .3)
    ax.set_xlabel("캘리브레이션 오차(%p)")
    ax.tick_params(axis="y", length=0)


syn = pd.read_csv(T / "T1_synth_scenarios.csv"); syn["e"] = (syn["cov"] - .8) * 100
real = pd.read_csv(T / "T6_real_coverage_H5.csv"); real["e"] = (real["cov"] - .8) * 100; real["ce"] = (real["cal"] - .8) * 100
stock = pd.read_csv(T / "T6c_real_coverage_by_stock.csv")
cal = pd.read_csv(T / "T4_H5_synth.csv"); cal["ce"] = (cal["cal"] - .8) * 100

# ---------------- 그림 2-1 적응형 콘포멀 예측의 동작 ----------------
ALPHA, GAMMA, CLIP, WARM = 0.20, 0.05, (0.02, 0.50), 20


def aci_cqr(lo, hi, y, warm):  # 04_실험코드/src_v4/03_score_calibrate_v4.py의 aci_cqr과 같은 규칙
    n = len(y); cl = np.full(n, np.nan); ch = np.full(n, np.nan); a = ALPHA; hist = []
    for t in range(n):
        w = hi[t] - lo[t]
        if t >= warm:
            k = math.ceil((len(hist) + 1) * (1 - a))
            m = (hist[-1] if k > len(hist) else hist[k - 1]) * w
            cl[t], ch[t] = lo[t] - m, hi[t] + m
            err = 0.0 if cl[t] <= y[t] <= ch[t] else 1.0
            a = min(max(a + GAMMA * (ALPHA - err), CLIP[0]), CLIP[1])
        bisect.insort(hist, max(lo[t] - y[t], y[t] - hi[t]) / w)
    return cl, ch


BAND = "#d5d9df"
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(S.W, 2.5), gridspec_kw={"width_ratios": [1, 2.1]})
lo, hi, y = -1.0, 1.0, -1.5
ax1.plot([0, 0], [lo, hi], color=BAND, lw=8, solid_capstyle="butt")
ax1.plot([0.5, 0.5], [lo - 0.4, hi + 0.4], color=S.ACC2, lw=3, solid_capstyle="butt")
ax1.scatter([0], [y], color=S.ACC, zorder=5, s=18)
ax1.annotate("", xy=(-0.25, y), xytext=(-0.25, lo), arrowprops=dict(arrowstyle="<->", color=S.ACC, lw=.8))
ax1.text(-0.35, (y + lo) / 2, "벗어난 거리", ha="right", va="center", color=S.ACC, fontsize=S.FS_SMALL)
ax1.annotate("", xy=(-0.75, hi), xytext=(-0.75, lo), arrowprops=dict(arrowstyle="<->", color="#555", lw=.8))
ax1.text(-0.8, 0, "구간 폭", ha="right", va="center", color="#555", fontsize=S.FS_SMALL)
for yy, y0 in ((hi + 0.4, hi), (lo - 0.4, lo)):
    ax1.annotate("", xy=(0.75, yy), xytext=(0.75, y0), arrowprops=dict(arrowstyle="<->", color=S.ACC2, lw=.8))
    ax1.text(0.8, (yy + y0) / 2, "Q × 구간 폭", va="center", color=S.ACC2, fontsize=S.FS_SMALL)
ax1.text(-2.55, -2.3, "점수 = 벗어난 거리 ÷ 구간 폭", fontsize=S.FS_SMALL)
ax1.set_xlim(-2.6, 1.9); ax1.set_ylim(-2.45, 1.9); ax1.set_xticks([]); ax1.set_yticks([])
for s in ("left", "bottom"):
    ax1.spines[s].set_visible(False)
ax1.set_title("(가) 하루의 점수와 구간 조정")
rng = np.random.default_rng(7)
n = 80; yv = rng.normal(0, 1.5, n)
lo = np.full(n, -1.2816); hi = np.full(n, 1.2816)
cl, ch = aci_cqr(lo, hi, yv, WARM)
ev = np.arange(n) >= WARM; d = np.arange(1, ev.sum() + 1)
y2, lo2, hi2, cl2, ch2 = yv[ev], lo[ev], hi[ev], cl[ev], ch[ev]
ax2.fill_between(d, lo2, hi2, color=BAND, step="mid", lw=0)
ax2.step(d, cl2, where="mid", color=S.ACC2, lw=1.1); ax2.step(d, ch2, where="mid", color=S.ACC2, lw=1.1)
miss = (y2 < cl2) | (y2 > ch2)
ax2.scatter(d[~miss], y2[~miss], s=6, color=S.INK, zorder=4)
ax2.scatter(d[miss], y2[miss], s=12, color=S.ACC, zorder=5)
ax2.set_xlim(0.5, len(d) + 0.5); ax2.set_ylim(-4.8, 4.8)
ax2.set_xlabel("날"); ax2.set_ylabel("로그수익률(표준화)")
ax2.set_title("(나) 모델 구간이 지나치게 좁은 경우")
fig.legend(handles=[Patch(fc=BAND, label="모델의 80% 예측구간"), Line2D([], [], color=S.ACC2, lw=1.6, label="보정한 구간"),
                    Line2D([], [], marker="o", color=S.INK, ls="", ms=3, label="실제값"), Line2D([], [], marker="o", color=S.ACC, ls="", ms=4, label="보정한 구간 밖의 실제값")],
           loc="outside lower center", ncol=4)
in_raw = np.mean((yv[ev] >= lo[ev]) & (yv[ev] <= hi[ev])) * 100; in_cal = np.mean((yv[ev] >= cl[ev]) & (yv[ev] <= ch[ev])) * 100
print(f"2-1 평가 60일: 모델 구간 {in_raw:.1f}%, 보정 구간 {in_cal:.1f}%")
S.save(fig, "fig2_1_적응형콘포멀.png")

# ---------------- 그림 3-1 실험의 흐름 ----------------
def box(a, x, y, w, h, head, body=""):
    a.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.004,rounding_size=0.012", fc="white", ec="#333", lw=.8))
    a.text(x, y + (0.022 if body else 0), head, ha="center", va="center", fontsize=S.FS, fontweight="bold")
    if body:
        a.text(x, y - 0.028, body, ha="center", va="center", fontsize=S.FS_SMALL, linespacing=1.25)


def arr(a, x1, y1, x2, y2):
    a.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#333", lw=.8))


fig, a = plt.subplots(figsize=(S.W, 4.6)); a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
ys = [.88, .695, .51, .325, .14]; H = .14
for i, (nm, y) in enumerate(zip(["데이터", "예측", "평가", "보정", "보정 후\n평가"], ys)):
    a.add_patch(Rectangle((0, y - .0925), 1, .185, fc="#f3f3f3" if i % 2 == 0 else "white", ec="none"))
    a.text(.065, y, nm, ha="center", va="center", fontsize=S.FS, fontweight="bold", linespacing=1.2)
XA, XB, Wb = .375, .785, .38
a.text(XA, .985, "합성 데이터", ha="center", fontsize=S.FS, color="#333")
a.text(XB, .985, "실제 주식", ha="center", fontsize=S.FS, color="#333")
box(a, XA, ys[0], Wb, H, "17개 시나리오", "금융 특성 4개 × 강도 단계\n시나리오마다 시계열 100개")
box(a, XB, ys[0], Wb, H, "미국과 한국의 대형주 10종목", "2017년 1월 ~ 2026년 9월")
box(a, (XA + XB) / 2, ys[1], XB - XA + Wb, H, "다음 날 로그수익률의 80% 예측구간",
    "TSFM 4종 × 입력 조건 4개 = 실험 조건 16개, 기준 모형 RW와 GARCH-t")
box(a, XA, ys[2], Wb, H, "캘리브레이션 오차", "L1과 특성별 강도 단계 (RQ1, RQ2)")
box(a, XB, ys[2], Wb, H, "캘리브레이션 오차, 분위수 손실", "RW와 비교 (RQ1), L1과 비교 (RQ2)")
box(a, (XA + XB) / 2, ys[3], XB - XA + Wb, H, "같은 예측구간에 적응형 콘포멀 예측 적용", "제로샷 예측은 그대로 두고 구간의 폭만 조정")
box(a, (XA + XB) / 2, ys[4], XB - XA + Wb, H, "보정 후 캘리브레이션 오차와 구간 폭", "RQ3")
for x in (XA, XB):
    for k in range(4):
        arr(a, x, ys[k] - H / 2, x, ys[k + 1] + H / 2)
S.save(fig, "fig3_1_실험흐름.png")

# ---------------- 그림 3-2 평가 단위 ----------------
fig, a = plt.subplots(figsize=(S.W, 2.1)); a.set_xlim(0, 10.4); a.set_ylim(0, 1); a.axis("off")
Y, Hh = .42, .15
a.add_patch(Rectangle((.2, Y), 3.4, Hh, fc=S.LIGHT, ec="#333", lw=.8))
a.text(1.9, Y + Hh / 2, "평가 단위 이전의 자료", ha="center", va="center", fontsize=S.FS_SMALL)
a.add_patch(Rectangle((3.8, Y), 1.6, Hh, fc="#d9d9d9", ec="#333", hatch="///", lw=.8))
a.add_patch(Rectangle((5.4, Y), 4.8, Hh, fc="white", ec="#333", lw=.8))
a.text(4.6, Y + Hh + .05, "초기화 기간 20일", ha="center", fontsize=S.FS_SMALL)
a.text(7.8, Y + Hh + .05, "평가 기간 60일", ha="center", fontsize=S.FS_SMALL, fontweight="bold")
a.annotate("", xy=(3.8, .8), xytext=(10.2, .8), arrowprops=dict(arrowstyle="<->", color="#333", lw=.8))
a.text(7.0, .85, "평가 단위 80일: 매일 다음 날을 예측", ha="center", fontsize=S.FS, fontweight="bold")
d0 = 9.4
a.plot([d0, d0], [Y - .02, Y + Hh + .02], color=S.ACC, lw=1.6)
a.annotate("", xy=(d0, Y - .1), xytext=(1.2, Y - .1), arrowprops=dict(arrowstyle="-|>", color=S.ACC, lw=.9))
a.text(3.4, Y - .21, "입력: 예측일 직전 21일 또는 252일의 종가", ha="center", fontsize=S.FS_SMALL, color=S.ACC)
a.text(d0, Y + Hh + .05, "예측일(예)", ha="center", fontsize=S.FS_SMALL, color=S.ACC)
a.text(4.6, .02, "예측은 하되 평가하지 않음\n(콘포멀 점수를 모음)", ha="center", fontsize=S.FS_SMALL, color="#444")
a.text(7.8, .02, "보정 전과 보정 후 구간을\n같은 60일로 평가", ha="center", fontsize=S.FS_SMALL, color="#444")
S.save(fig, "fig3_2_평가단위.png")

# ---------------- 그림 3-3 실제 주가의 세 특성 (AAPL) ----------------
dpx = pd.read_parquet(sys.argv[1])["close"].loc["2019-07-01":"2021-06-30"]
r = np.log(dpx).diff().dropna() * 100
sd = r.std()
from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression  # noqa: E402
best = None
for seed in range(10):
    np.random.seed(seed)
    try:
        m = MarkovRegression(r.values, k_regimes=2, switching_variance=True).fit(search_reps=20, disp=False)
    except Exception:
        continue
    if best is None or m.llf > best.llf:
        best = m
hi_ = int(np.argmax([best.params[-2], best.params[-1]]))
turb = pd.Series(best.smoothed_marginal_probabilities[:, hi_], index=r.index) > 0.5
vol20 = r.rolling(20).std()


def shade(ax, mask):
    on, start = False, None
    idx = mask.index
    for i, v in enumerate(mask.values):
        if v and not on:
            on, start = True, idx[i]
        if (not v or i == len(mask) - 1) and on:
            ax.axvspan(start, idx[i], color=S.SHADE, alpha=.6, lw=0); on = False


fig, ax = plt.subplots(3, 1, figsize=(S.W, 4.8), sharex=True, gridspec_kw={"height_ratios": [1, 1.4, 1]})
for a_ in ax:
    shade(a_, turb)
ax[0].plot(dpx.index, dpx.values, color=S.INK, lw=.9); ax[0].set_ylabel("종가(달러)"); ax[0].set_title("(가) 종가")
out = r.abs() > 3 * sd
ax[1].axhspan(-3 * sd, 3 * sd, color=S.LIGHT, lw=0)
ax[1].plot(r.index, r.values, color=S.INK, lw=.6)
ax[1].scatter(r.index[out], r[out], color=S.ACC, s=9, zorder=3)
ax[1].set_ylabel("로그수익률(%)"); ax[1].set_title("(나) 로그수익률")
ax[2].plot(vol20.index, vol20.values, color=S.INK, lw=.9)
ax[2].set_ylabel("변동성(%)"); ax[2].set_title("(다) 변동성(직전 20거래일)")
import matplotlib.dates as mdates  # noqa: E402
ax[2].xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
fig.align_ylabels(ax)
S.save(fig, "fig3_3_AAPL_특성.png")
print("3-3 AAPL sd %.2f, 3sd 밖 %d일" % (sd, out.sum()))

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
ax.axhline(sig, color=S.MID, lw=1.0, ls="--", label=f"L1: 날마다 {sig:.2f}%")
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


strip_pair(gs[2], "regime_freq", "(다) 국면 전환 빈도: 국면이 바뀌는 횟수만 다르다", levels=("L4", "L5"))
strip_pair(gs[3], "regime_size", "(라) 국면 전환 크기: 국면이 바뀔 때 일별 표준편차의 차이만 다르다", last=True)
fig.align_ylabels()
S.save(fig, "fig3_4_합성특성.png")

# ---------------- 그림 4-1 L1 오차 ----------------
ROWS1 = ROWS + [("oracle", 0, "-")]
fig, ax = plt.subplots(figsize=(S.W, 4.3))
cond_axes(ax, ROWS1)
for i, (m, L_, k) in enumerate(ROWS1):
    g = syn[(syn.model == m) & (syn.L == L_) & (syn.input == k)]
    l1 = g[g.scenario == "L1"].e.iloc[0]; y = len(ROWS1) - 1 - i
    ax.plot([g.e.min(), g.e.max()], [y, y], color=S.MID, lw=2.4, solid_capstyle="butt", zorder=2)
    ax.plot(l1, y, "o", color=S.INK, ms=4.5, zorder=3)
ax.set_yticks(range(len(ROWS1)), [lab(*r_) for r_ in ROWS1][::-1])
fig.legend(handles=[Line2D([], [], marker="o", color=S.INK, ls="", ms=4.5, label="L1(특성 없음)"),
                   Line2D([], [], color=S.MID, lw=2.4, label="17개 시나리오의 최솟값~최댓값"),
                   Patch(fc=S.OKBAND, label="허용 범위(2%p) 안쪽")], loc="outside lower center", ncol=3)
S.save(fig, "fig4_1_L1오차.png")

# ---------------- 그림 4-2 실제 10종목 ----------------
fig, ax = plt.subplots(figsize=(S.W, 4.2))
cond_axes(ax, ROWS)
for i, (m, L_, k) in enumerate(ROWS):
    y = len(ROWS) - 1 - i
    st = stock[(stock.model == m) & (stock.L == L_) & (stock.input == k)].iloc[0, 3:].astype(float)
    st = (st - .8) * 100 if st.max() < 1.5 else st - 80
    ax.plot([st.min(), st.max()], [y, y], color="#bbbbbb", lw=2.4, solid_capstyle="butt", zorder=1)
    g = real[(real.model == m) & (real.L == L_) & (real.input == k)].set_index("panel")
    ax.plot(g.loc["US", "e"], y + .2, marker="^", color=S.ACC2, ls="", ms=3.8, zorder=3)
    ax.plot(g.loc["KR", "e"], y - .2, marker="v", color=S.ACC, ls="", ms=3.8, zorder=3)
    ax.plot(g.loc["ALL", "e"], y, "o", color=S.INK, ms=4.5, zorder=4)
ax.set_yticks(range(len(ROWS)), [lab(*r_) for r_ in ROWS][::-1])
fig.legend(handles=[Line2D([], [], marker="o", color=S.INK, ls="", ms=4.5, label="10종목 전체"),
                   Line2D([], [], marker="^", color=S.ACC2, ls="", ms=3.8, label="미국 5종목"),
                   Line2D([], [], marker="v", color=S.ACC, ls="", ms=3.8, label="한국 5종목"),
                   Line2D([], [], color="#bbbbbb", lw=2.4, label="종목별 최솟값~최댓값"),
                   Patch(fc=S.OKBAND, label="허용 범위(2%p) 안쪽")], loc="outside lower center", ncol=3)
S.save(fig, "fig4_2_실제오차.png")

# ---------------- 그림 5-1 합성 L1과 실제 ----------------
fig, ax = plt.subplots(figsize=(S.W, 4.4))
lim = (-6, 9)
ax.fill_between(lim, [lim[0] - 2, lim[1] - 2], [lim[0] + 2, lim[1] + 2], color=S.OKBAND, zorder=0, lw=0)
ax.plot(lim, lim, color=S.MID, ls="--", lw=.9)
mk = {(21, "return"): "o", (21, "price"): "s", (252, "return"): "^", (252, "price"): "D"}
for m, L_, k in ROWS:
    x = syn[(syn.model == m) & (syn.L == L_) & (syn.input == k) & (syn.scenario == "L1")].e.iloc[0]
    y = real[(real.model == m) & (real.L == L_) & (real.input == k) & (real.panel == "ALL")].e.iloc[0]
    ax.plot(x, y, marker=mk[(L_, k)], color=S.MODEL[NM[m]], ls="", ms=5, mec="white", mew=.5)
ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal")
ax.set_xlabel("합성 데이터 L1의 캘리브레이션 오차(%p)"); ax.set_ylabel("실제 10종목의 캘리브레이션 오차(%p)")
h = [Line2D([], [], marker="o", color=S.MODEL[NM[m]], ls="", ms=5, label=NM[m]) for m in TS + ["rw", "garch_t"]]
h += [Line2D([], [], marker=mk[c], color="#555", ls="", ms=4.5, label=f"{KIND[c[1]]} {c[0]}일") for c in CONDS]
h += [Line2D([], [], color=S.MID, ls="--", label="두 값이 같은 선"), Patch(fc=S.OKBAND, label="차이 2%p 안쪽")]
ax.legend(handles=h, loc="center left", bbox_to_anchor=(1.02, .5))
S.save(fig, "fig5_1_L1과_실제.png")

# ---------------- 그림 5-2 이원 분산분석 ----------------
b5 = pd.read_csv(P / "b5_variance_share.csv")
fig, ax = plt.subplots(figsize=(S.W, 2.3))
cols = [S.ACC2, "#a9bfe3", "#f2f2f2"]; names = ["실험 조건", "시나리오(실제 주식은 종목)", "나머지"]
labels = ["합성 데이터", "합성 데이터\n(TimesFM 가격 252일 제외)", "실제 주식", "실제 주식\n(TimesFM 가격 252일 제외)"]
rows = list(b5.itertuples())
for i, r_ in enumerate(rows):
    y = len(rows) - 1 - i; left = 0
    for j, (x, c) in enumerate(zip([r_.share_cond, r_.share_other, r_.share_rest], cols)):
        ax.barh(y, x, left=left, color=c, height=.55, edgecolor="#666", lw=.5)
        if x > 7:
            ax.text(left + x / 2, y, f"{x:.1f}%", ha="center", va="center", fontsize=S.FS_SMALL, color="white" if j == 0 else S.INK)
        left += x
ax.set_yticks(range(len(rows)), labels[::-1]); ax.set_xlim(0, 100); ax.set_xlabel("캘리브레이션 오차의 변동 가운데 설명하는 비율(%)")
ax.tick_params(axis="y", length=0)
ax.legend(handles=[Patch(fc=c, ec="#666", lw=.5) for c in cols], labels=names, ncol=3, loc="lower center", bbox_to_anchor=(.4, 1.0))
S.save(fig, "fig5_2_ANOVA.png")

# ---------------- 그림 6-1 보정 전후 (304차: 두 패널 모두 빈 점=보정 전, 찬 점=보정 후) ----------------
fig, axs = plt.subplots(1, 2, figsize=(S.W, 4.3), sharey=True)
for ax, ttl in zip(axs, ["(가) 합성 데이터(L1)", "(나) 실제 10종목"]):
    cond_axes(ax, ROWS); ax.set_title(ttl)
for i, (m, L_, k) in enumerate(ROWS):
    y = len(ROWS) - 1 - i
    g = syn[(syn.model == m) & (syn.L == L_) & (syn.input == k)].set_index("scenario").e
    c = cal[(cal.model == m) & (cal.L == L_) & (cal.input == k)].set_index("scenario").ce
    axs[0].plot([g.min(), g.max()], [y, y], color="#cfcfcf", lw=.9, zorder=1)
    axs[0].plot([c.min(), c.max()], [y, y], color=S.INK, lw=.9, zorder=2)
    axs[0].plot(g["L1"], y, "o", mfc="white", mec=S.INK, ms=4.5, mew=.8, zorder=3)
    axs[0].plot(c["L1"], y, "o", color=S.INK, ms=4.5, zorder=4)
    rr = real[(real.model == m) & (real.L == L_) & (real.input == k) & (real.panel == "ALL")].iloc[0]
    axs[1].plot([(rr.cal_lo90 - .8) * 100, (rr.cal_hi90 - .8) * 100], [y, y], color=S.INK, lw=.9)
    axs[1].plot(rr.e, y, "o", mfc="white", mec=S.INK, ms=4.5, mew=.8)
    axs[1].plot(rr.ce, y, "o", color=S.INK, ms=4.5)
axs[0].set_yticks(range(len(ROWS)), [lab(*r_) for r_ in ROWS][::-1]); axs[1].tick_params(axis="y", left=False)
fig.legend(handles=[Line2D([], [], marker="o", mfc="white", mec=S.INK, ls="", ms=4.5, label="보정 전"),
                    Line2D([], [], marker="o", color=S.INK, ls="", ms=4.5, label="보정 후"),
                    Line2D([], [], color="#cfcfcf", lw=.9, label="(가) 보정 전 17개 시나리오 범위"),
                    Line2D([], [], color=S.INK, lw=.9, label="(가) 보정 후 범위, (나) 90% 신뢰구간"),
                    Patch(fc=S.OKBAND, label="허용 범위(2%p) 안쪽")], loc="outside lower center", ncol=3)
S.save(fig, "fig6_1_보정전후_오차.png")
print("ok")
