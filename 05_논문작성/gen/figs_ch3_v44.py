# -*- coding: utf-8 -*-
"""3장(v4.4) 그림 3개: 흐름도(4레인), 실제 주가 특성(가격·수익률·변동성), 합성 L1 vs 특성별 L5.
사용: python figs_ch3_v44.py <us_yf_AAPL.parquet>
"""
import sys, pathlib, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, koreanize_matplotlib  # noqa: F401
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "04_실험코드" / "src_v4"))
import config_v4 as C  # noqa: E402
import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location("gen", HERE.parents[1] / "04_실험코드" / "src_v4" / "01_generate_synthetic_v4.py")
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)

F = str(HERE.parent / "figs" / "v4") + "/"
plt.rcParams.update({"figure.dpi": 150, "font.size": 10, "axes.unicode_minus": False})
GRAY, RED, SHADE = "#555555", "#c0392b", "#f4c7c3"

# ---------------- 그림 3-1 흐름도: 가로 4레인 ----------------
def box(a, x, y, w, h, txt, fs=9.5, bold_first=True):
    a.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.006,rounding_size=0.012",
                               fc="white", ec="#333", lw=1))
    lines = txt.split("\n")
    a.text(x, y + (0.022 if len(lines) > 1 else 0), lines[0], ha="center", va="center", fontsize=fs, fontweight="bold" if bold_first else None)
    if len(lines) > 1:
        a.text(x, y - 0.03, "\n".join(lines[1:]), ha="center", va="center", fontsize=fs - 1, linespacing=1.35)

def arr(a, x1, y1, x2, y2, txt=None):
    a.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.1))
    if txt:
        a.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.035, txt, ha="center", fontsize=8.5, color="#333")

fig, a = plt.subplots(figsize=(10, 6.4)); a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
lanes = [("데이터", .86), ("예측", .62), ("평가", .38), ("보정", .14)]
for i, (nm, y) in enumerate(lanes):
    a.add_patch(Rectangle((0, y - .115), 1, .23, fc="#f3f3f3" if i % 2 == 0 else "white", ec="none"))
    a.text(.055, y, nm, ha="center", va="center", fontsize=12, fontweight="bold", color="#333")
XA, XB, W = .37, .79, .34
box(a, XA, .86, W, .16, "합성 데이터\n특성 4종 × 강도 L1~L5 = 17개 시나리오\n시나리오마다 시계열 100개")
box(a, XB, .86, W, .16, "실제 주식\n미국 5종목 + 한국 5종목\n2017년 1월 ~ 2026년 9월")
arr(a, XB - W / 2, .86, XA + W / 2, .86, "특성 강도 측정")
box(a, (XA + XB) / 2, .62, XB - XA + W, .16, "TSFM 4종 × 입력 조건 4개 = 16개 실험 조건, 기준 모형 RW·GARCH-t\n입력: 최근 21일 또는 252일의 로그수익률이나 가격\n출력: 다음 날 로그수익률의 80% 예측구간")
box(a, XA, .38, W, .16, "실험 1 (RQ1, H1~H4)\n특성 강도에 따른\n캘리브레이션 오차")
box(a, XB, .38, W, .16, "실험 2 (RQ2, H5)\n실제 주식의 캘리브레이션 오차와\n분위수 손실(RW와 비교)")
box(a, (XA + XB) / 2, .14, XB - XA + W, .16, "실험 3 (RQ3, H6)\n실험 1·2의 예측구간을 적응형 콘포멀 예측으로 조정\n보정 후 캘리브레이션 오차와 구간 폭")
for x in (XA, XB):
    arr(a, x, .78, x, .70); arr(a, x, .54, x, .46); arr(a, x, .30, x, .22)
fig.tight_layout(); fig.savefig(F + "fig3_1_흐름도_v2.png"); plt.close()

# ---------------- 그림 3-2 실제 주가 (AAPL) ----------------
d = pd.read_parquet(sys.argv[1])["close"]
d = d.loc["2019-07-01":"2021-06-30"]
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
var = [best.params[-2], best.params[-1]]
hi = int(np.argmax(var))
p_turb = pd.Series(best.smoothed_marginal_probabilities[:, hi], index=r.index)
turb = p_turb > 0.5
vol20 = r.rolling(20).std()

def shade(ax, mask):
    on, start = False, None
    idx = mask.index
    for i, v in enumerate(mask.values):
        if v and not on: on, start = True, idx[i]
        if (not v or i == len(mask) - 1) and on:
            ax.axvspan(start, idx[i], color=SHADE, alpha=.6, lw=0); on = False

fig, ax = plt.subplots(3, 1, figsize=(10, 8.2), sharex=True, gridspec_kw={"height_ratios": [1, 1.4, 1]})
for a_ in ax: shade(a_, turb)
ax[0].plot(d.index, d.values, color="#222", lw=1.1)
ax[0].set_ylabel("종가(달러)")
out = r.abs() > 3 * sd
ax[1].axhspan(-3 * sd, 3 * sd, color="#e6e6e6", lw=0)
ax[1].plot(r.index, r.values, color="#222", lw=.8)
ax[1].scatter(r.index[out], r[out], color=RED, s=22, zorder=3, label="±3 표준편차 밖(정규분포라면 0.27%)")
ax[1].set_ylabel("하루 로그수익률(%)")
ax[1].set_title(f"(나) 하루 수익률: 회색 띠 밖의 날 {out.sum()}일({out.mean()*100:.1f}%) → 두꺼운 꼬리", loc="left", fontsize=11)
ax[1].legend(loc="lower left", fontsize=8.5, frameon=False)
ax[2].plot(vol20.index, vol20.values, color="#222", lw=1.1)
ax[2].set_ylabel("최근 20일\n표준편차(%)")
ax[2].set_title("(다) 최근 20일 변동: 큰 변동이 한동안 이어짐 → 변동성 군집", loc="left", fontsize=11)
ax[0].set_title("(가) 가격 (음영: 마르코프 국면전환 모형이 격변 국면으로 추정한 기간)", loc="left", fontsize=11)
fig.tight_layout(); fig.savefig(F + "fig3_2_실제주가_특성.png"); plt.close()
print("AAPL", round(sd, 2), int(out.sum()), round(float(turb.mean()), 3))

# ---------------- 그림 3-3 합성 L1 vs 특성별 L5 ----------------
s = 69  # 예시: 군집 L5의 변동 차이가 잘 보이면서 그림 범위(±15%)를 넘지 않는 시계열
dr = G.base_draws(s)
B = 200
L = C.LEVELS
rows = [("L1: 특성 없음(기준 데이터)", G.generate("L1", "NONE", {}, dr)[0], None),
        ("변동성 군집 L5: 변동이 큰 기간과 작은 기간이 각각 이어진다", G.gen_cluster(L["cluster_ab"]["L5"], dr)[0], None),
        ("두꺼운 꼬리 L5: 회색 띠 밖의 극단값이 L1보다 잦다", G.gen_tail(L["tail_nu"]["L5"], dr)[0], None)]
rf = G.gen_regime(L["regime_freq"]["L5"], dr); rs = G.gen_regime(L["regime_size"]["L5"], dr)
rows += [("전환 빈도 L5: 격변 국면(음영)이 자주 나타난다", rf[0], rf[2]),
         ("전환 크기 L5: 격변 국면(음영) 안의 변동이 크다", rs[0], rs[2])]
sig = C.SIGMA * 100
fig, ax = plt.subplots(5, 1, figsize=(10, 11), sharex=True)
for a_, (ttl, x, st) in zip(ax, rows):
    x = x[B:] * 100; t = np.arange(len(x))
    if st is not None:
        stt = pd.Series(st[B:] == 1)
        on = False
        for i, v in enumerate(stt.values):
            if v and not on: on, s0 = True, i
            if (not v or i == len(stt) - 1) and on:
                a_.axvspan(s0, i, color=SHADE, alpha=.6, lw=0); on = False
    a_.axhspan(-3 * sig, 3 * sig, color="#e6e6e6", lw=0)
    a_.plot(t, x, color="#222", lw=.7)
    o = np.abs(x) > 3 * sig
    a_.scatter(t[o], x[o], color=RED, s=16, zorder=3)
    a_.set_ylim(-16, 16); a_.set_ylabel("%")
    a_.set_title(ttl, loc="left", fontsize=11)
ax[-1].set_xlabel("날짜(일)")
fig.text(0.99, 0.005, "회색 띠: L1 기준 ±3 표준편차(±6.3%), 빨간 점: 띠 밖의 날, 음영: 격변 국면. 다섯 시계열은 같은 난수로 만든 예시 하나이다.", ha="right", fontsize=9, color="#444")
fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(F + "fig3_3_합성_L1_L5_v2.png"); plt.close()
print("done")
