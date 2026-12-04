# -*- coding: utf-8 -*-
"""3장(v5) 그림 4개: 뼈대 v21의 용어로 다시 그림. 데이터와 계산은 v4.4~v4.6 그림과 같다.
사용: python figs_ch3_v5.py <us_yf_AAPL.parquet>
"""
import sys, pathlib, importlib.util, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, koreanize_matplotlib  # noqa: F401
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parents[1] / "04_실험코드" / "src_v4"
sys.path.insert(0, str(SRC))
import config_v4 as C  # noqa: E402
spec = importlib.util.spec_from_file_location("gen", SRC / "01_generate_synthetic_v4.py")
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
F = HERE.parent / "figs" / "v5"; F.mkdir(parents=True, exist_ok=True); F = str(F) + "/"
plt.rcParams.update({"figure.dpi": 150, "font.size": 10.5, "axes.unicode_minus": False})
DARK, MID, LIGHT, SHADE = "#222222", "#888888", "#e6e6e6", "#d9d9d9"
ACC = "#c0392b"


# ---------------- 그림 3-1 실험의 흐름 ----------------
def box(a, x, y, w, h, head, body=""):
    a.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.004,rounding_size=0.01", fc="white", ec="#333", lw=1))
    a.text(x, y + (0.018 if body else 0), head, ha="center", va="center", fontsize=10, fontweight="bold")
    if body:
        a.text(x, y - 0.024, body, ha="center", va="center", fontsize=9, linespacing=1.3)


def arr(a, x1, y1, x2, y2):
    a.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.1))


fig, a = plt.subplots(figsize=(10, 7.2)); a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
ys = [.90, .71, .52, .33, .14]
for i, (nm, y) in enumerate(zip(["데이터", "예측", "평가", "보정", "보정 후 평가"], ys)):
    a.add_patch(Rectangle((0, y - .09), 1, .18, fc="#f3f3f3" if i % 2 == 0 else "white", ec="none"))
    a.text(.07, y, nm, ha="center", va="center", fontsize=11.5, fontweight="bold")
XA, XB, W, H = .38, .79, .35, .13
a.text(XA, .985, "합성 데이터", ha="center", fontsize=10.5, color="#333")
a.text(XB, .985, "실제 주식", ha="center", fontsize=10.5, color="#333")
box(a, XA, ys[0], W, H, "17개 시나리오", "금융 특성 4개 × 강도 단계, 시나리오마다 시계열 100개")
box(a, XB, ys[0], W, H, "미국과 한국의 대형주 10종목", "2017년 1월 ~ 2026년 9월")
box(a, (XA + XB) / 2, ys[1], XB - XA + W, H, "다음 날 로그수익률의 80% 예측구간",
    "TSFM 4종 × 입력 조건 4개 = 실험 조건 16개, 기준 모형 RW와 GARCH-t")
box(a, XA, ys[2], W, H, "캘리브레이션 오차", "L1과 특성별 강도 단계 (RQ1, RQ2)")
box(a, XB, ys[2], W, H, "캘리브레이션 오차, 분위수 손실", "RW와 비교 (RQ1, RQ2)")
box(a, (XA + XB) / 2, ys[3], XB - XA + W, H, "같은 예측구간에 적응형 콘포멀 예측 적용",
    "제로샷 예측은 그대로 두고 구간의 양 끝만 조정")
box(a, (XA + XB) / 2, ys[4], XB - XA + W, H, "보정 후 캘리브레이션 오차와 구간 폭", "RQ3")
for x in (XA, XB):
    for k in range(4):
        arr(a, x, ys[k] - H / 2, x, ys[k + 1] + H / 2)
fig.tight_layout(); fig.savefig(F + "fig3_1_실험흐름.png"); plt.close()

# ---------------- 그림 3-2 평가 단위 (길이는 비율대로 그리지 않음) ----------------
fig, a = plt.subplots(figsize=(10, 3.6)); a.set_xlim(0, 10.4); a.set_ylim(0, 1); a.axis("off")
Y, Hh = .42, .14
a.add_patch(Rectangle((.2, Y), 3.4, Hh, fc=LIGHT, ec="#333"))
a.text(1.9, Y + Hh / 2, "평가 단위 이전의 자료", ha="center", va="center", fontsize=10)
a.add_patch(Rectangle((3.8, Y), 1.6, Hh, fc=SHADE, ec="#333", hatch="///"))
a.add_patch(Rectangle((5.4, Y), 4.8, Hh, fc="white", ec="#333"))
a.text(4.6, Y + Hh + .04, "초기화 기간 20일", ha="center", fontsize=10)
a.text(7.8, Y + Hh + .04, "평가 기간 60일", ha="center", fontsize=10, fontweight="bold")
a.annotate("", xy=(3.8, .74), xytext=(10.2, .74), arrowprops=dict(arrowstyle="<->", color="#333"))
a.text(7.0, .78, "평가 단위 80일: 매일 다음 날을 예측", ha="center", fontsize=10.5, fontweight="bold")
d0 = 9.4
a.plot([d0, d0], [Y - .02, Y + Hh + .02], color=ACC, lw=2)
a.annotate("", xy=(d0, Y - .1), xytext=(1.2, Y - .1), arrowprops=dict(arrowstyle="-|>", color=ACC, lw=1.2))
a.text(3.4, Y - .19, "입력: 예측일 직전 21일 또는 252일의 종가", ha="center", fontsize=9.5, color=ACC)
a.text(d0, Y + Hh + .04, "예측일(예)", ha="center", fontsize=9.5, color=ACC)
a.text(4.6, .06, "예측은 하되 평가하지 않음\n(콘포멀 점수를 모음)", ha="center", fontsize=9, color="#444")
a.text(7.8, .06, "보정 전과 보정 후 구간을\n같은 60일로 평가", ha="center", fontsize=9, color="#444")
fig.tight_layout(); fig.savefig(F + "fig3_2_평가단위.png"); plt.close()

# ---------------- 그림 3-3 실제 주가의 세 특성 (AAPL) ----------------
d = pd.read_parquet(sys.argv[1])["close"].loc["2019-07-01":"2021-06-30"]
r = np.log(d).diff().dropna() * 100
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
hi = int(np.argmax([best.params[-2], best.params[-1]]))
turb = pd.Series(best.smoothed_marginal_probabilities[:, hi], index=r.index) > 0.5
vol20 = r.rolling(20).std()


def shade(ax, mask):
    on, start = False, None
    idx = mask.index
    for i, v in enumerate(mask.values):
        if v and not on:
            on, start = True, idx[i]
        if (not v or i == len(mask) - 1) and on:
            ax.axvspan(start, idx[i], color="#f4c7c3", alpha=.6, lw=0); on = False


fig, ax = plt.subplots(3, 1, figsize=(10, 8.2), sharex=True, gridspec_kw={"height_ratios": [1, 1.4, 1]})
for a_ in ax:
    shade(a_, turb)
ax[0].plot(d.index, d.values, color=DARK, lw=1.1); ax[0].set_ylabel("종가(달러)")
ax[0].set_title("(가) 종가", loc="left", fontsize=11)
out = r.abs() > 3 * sd
ax[1].axhspan(-3 * sd, 3 * sd, color=LIGHT, lw=0)
ax[1].plot(r.index, r.values, color=DARK, lw=.8)
ax[1].scatter(r.index[out], r[out], color=ACC, s=22, zorder=3)
ax[1].set_ylabel("로그수익률(%)"); ax[1].set_title("(나) 로그수익률", loc="left", fontsize=11)
ax[2].plot(vol20.index, vol20.values, color=DARK, lw=1.1)
ax[2].set_ylabel("변동성(%)"); ax[2].set_title("(다) 변동성(직전 20거래일)", loc="left", fontsize=11)
fig.tight_layout(); fig.savefig(F + "fig3_3_AAPL_특성.png"); plt.close()
print("AAPL sd %.2f, 3sd 밖 %d일(%.1f%%), 고변동성 국면 비율 %.3f" % (sd, out.sum(), out.mean() * 100, turb.mean()))

# ---------------- 그림 3-4 합성 데이터의 특성별 L5와 L1 ----------------
B, S = 200, 69
dd0 = G.base_draws(S)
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


rf_sig = regime_sigma(L["regime_freq"]["L5"], dd0)
rs_sig = regime_sigma(L["regime_size"]["L5"], dd0)
rf2_sig = regime_sigma(L["regime_freq"]["L2"], dd0)
rs2_sig = regime_sigma(L["regime_size"]["L2"], dd0)
z_all, t_all = [], []
for s in range(100):
    dd = G.base_draws(s)
    z_all.append(dd["z"][B:] * sig)
    t_all.append(G.gen_tail(L["tail_nu"]["L5"], dd)[0][B:] * 100)
z_all, t_all = np.concatenate(z_all), np.concatenate(t_all)
thr = 3 * sig
p1, p5 = (np.abs(z_all) > thr).mean() * 100, (np.abs(t_all) > thr).mean() * 100

fig = plt.figure(figsize=(10, 13))
gs = fig.add_gridspec(4, 1, hspace=.5, height_ratios=[1, 1, 1.25, 1.25])


def line_panel(ax, y, ttl, step=False):
    ax.axhline(sig, color=MID, lw=1.4, ls="--", label=f"L1: 날마다 {sig:.2f}%")
    ax.plot(t, y, color=DARK, lw=1.2, label="L5", drawstyle="steps-post" if step else "default")
    ax.set_ylim(0, max(9, y.max() * 1.1)); ax.set_xlim(0, t[-1])
    ax.set_ylabel("일별 표준편차(%)"); ax.set_title(ttl, loc="left", fontsize=11.5)
    ax.legend(loc="upper right", fontsize=9, frameon=False)


def strip_pair(cell, k, ttl, last=False, levels=("L2", "L5")):
    sub = cell.subgridspec(2, 1, hspace=.12)
    for r, lv in enumerate(levels):
        ax = fig.add_subplot(sub[r])
        par = L[k][lv]; y = regime_sigma(par, dd0)
        ax.axhline(sig, color=MID, lw=1.2, ls="--")
        ax.plot(t, y, color=DARK, lw=1.2, drawstyle="steps-post")
        ax.set_ylim(0, 6.6); ax.set_yticks([0, 2, 4, 6]); ax.set_xlim(0, t[-1])
        lo, hi = y.min(), y.max()
        txt = (f"{lv}   평균 지속 기간 {par['dur_calm']:.1f}일 / {par['dur_turb']:.1f}일 (저변동성 / 고변동성)" if k == "regime_freq"
               else f"{lv}   일별 표준편차 {lo:.2f}% / {hi:.2f}% (저변동성 / 고변동성)")
        ax.text(.01, .93, txt, transform=ax.transAxes, ha="left", va="top", fontsize=9.5, color=DARK,
                bbox=dict(fc="white", ec="none", pad=1))
        if r == 0:
            ax.set_title(ttl, loc="left", fontsize=11.5); ax.tick_params(labelbottom=False)
        elif last:
            ax.set_xlabel("날짜(일)")
        ax.set_ylabel("(%)", fontsize=9)


ax = fig.add_subplot(gs[0]); line_panel(ax, cl_sig, "(가) 군집")
ax = fig.add_subplot(gs[1])
from scipy import stats as _st  # noqa: E402
nu5 = L["tail_nu"]["L5"]; sc5 = sig * np.sqrt((nu5 - 2) / nu5)
xx = np.linspace(-12, 12, 1201)
ax.plot(xx, _st.norm.pdf(xx, 0, sig), color=MID, lw=1.6, ls="--", label="L1(정규분포)")
ax.plot(xx, _st.t.pdf(xx / sc5, nu5) / sc5, color=DARK, lw=1.4, label=f"L5(t분포, 자유도 {nu5:.2f})")
ax.set_yscale("log"); ax.set_ylim(1e-5, 1); ax.set_xlim(-12, 12)
ax.set_yticks([1, 1e-2, 1e-4]); ax.set_yticklabels(["1", "0.01", "0.0001"]); ax.minorticks_off()
for v in (-thr, thr):
    ax.axvline(v, color=DARK, lw=.9, ls=":")
ax.set_xlabel("로그수익률(%)"); ax.set_ylabel("밀도(로그 눈금)")
ax.set_title("(나) 두꺼운 꼬리", loc="left", fontsize=11.5)
ax.legend(loc="upper right", fontsize=9, frameon=False)
strip_pair(gs[2], "regime_freq", "(다) 국면 전환 빈도: 두 국면의 표준편차는 같고 지속 기간만 다르다", levels=("L4", "L5"))
strip_pair(gs[3], "regime_size", "(라) 국면 전환 크기: 지속 기간은 같고 두 국면의 표준편차만 다르다", last=True)
fig.savefig(F + "fig3_4_합성특성.png", bbox_inches="tight"); plt.close()
print("꼬리 3sd 밖 L1 %.2f%% L5 %.2f%%; 빈도 L5 수준 %s; 크기 L5 수준 %s" % (p1, p5, np.unique(rf_sig.round(2)), np.unique(rs_sig.round(2))))
