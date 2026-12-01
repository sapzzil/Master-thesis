# -*- coding: utf-8 -*-
"""3장(v4.5) 그림: 흐름도(5단계), 평가 단위 시간축, 합성 특성(특성마다 그 특성을 정의하는 양을 그림)."""
import sys, pathlib, importlib.util, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, koreanize_matplotlib  # noqa: F401
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parents[1] / "04_실험코드" / "src_v4"
sys.path.insert(0, str(SRC))
import config_v4 as C  # noqa: E402
spec = importlib.util.spec_from_file_location("gen", SRC / "01_generate_synthetic_v4.py")
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
F = str(HERE.parent / "figs" / "v4") + "/"
plt.rcParams.update({"figure.dpi": 150, "font.size": 10.5, "axes.unicode_minus": False})
DARK, MID, LIGHT = "#222222", "#888888", "#e6e6e6"
ACC = "#c0392b"

# ---------------- 그림 3-1 흐름도: 다섯 단계 ----------------
def box(a, x, y, w, h, head, body=""):
    a.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.004,rounding_size=0.01", fc="white", ec="#333", lw=1))
    a.text(x, y + (0.018 if body else 0), head, ha="center", va="center", fontsize=10, fontweight="bold")
    if body:
        a.text(x, y - 0.024, body, ha="center", va="center", fontsize=9, linespacing=1.3)

def arr(a, x1, y1, x2, y2):
    a.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.1))

fig, a = plt.subplots(figsize=(10, 7.2)); a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
ys = [.90, .71, .52, .33, .14]
names = ["① 데이터", "② 예측", "③ 평가", "④ 보정", "⑤ 보정 후 평가"]
for i, (nm, y) in enumerate(zip(names, ys)):
    a.add_patch(Rectangle((0, y - .09), 1, .18, fc="#f3f3f3" if i % 2 == 0 else "white", ec="none"))
    a.text(.07, y, nm, ha="center", va="center", fontsize=11.5, fontweight="bold")
XA, XB, W, H = .38, .79, .35, .13
a.text(XA, .985, "실험 1: 합성 데이터", ha="center", fontsize=10.5, color="#333")
a.text(XB, .985, "실험 2: 실제 주식", ha="center", fontsize=10.5, color="#333")
box(a, XA, ys[0], W, H, "합성 데이터 17개 시나리오", "특성 4종 × 강도 L1~L5, 시나리오마다 시계열 100개")
box(a, XB, ys[0], W, H, "실제 주식 10종목", "미국 5 + 한국 5, 2017년 1월 ~ 2026년 9월")
box(a, (XA + XB) / 2, ys[1], XB - XA + W, H, "같은 모델로 다음 날 로그수익률의 80% 예측구간", "TSFM 4종 × 입력 조건 4개 = 16개 실험 조건, 기준 모형 RW·GARCH-t")
box(a, XA, ys[2], W, H, "특성 강도에 따른 캘리브레이션 오차", "RQ1: H1~H4")
box(a, XB, ys[2], W, H, "캘리브레이션 오차, 분위수 손실(RW와 비교)", "RQ2: H5")
box(a, (XA + XB) / 2, ys[3], XB - XA + W, H, "실험 3: 같은 예측구간을 적응형 콘포멀 예측으로 조정", "모델은 그대로 두고 구간의 양 끝만 넓히거나 좁힘")
box(a, (XA + XB) / 2, ys[4], XB - XA + W, H, "보정 후 캘리브레이션 오차와 구간 폭", "RQ3: H6")
for x in (XA, XB):
    for k in range(4):
        arr(a, x, ys[k] - H / 2, x, ys[k + 1] + H / 2)
fig.tight_layout(); fig.savefig(F + "fig3_1_흐름도_v3.png"); plt.close()

# ---------------- 그림 3-2 평가 단위 시간축 (길이는 비율대로 그리지 않음) ----------------
fig, a = plt.subplots(figsize=(10, 3.6)); a.set_xlim(0, 10.4); a.set_ylim(0, 1); a.axis("off")
Y, Hh = .42, .14
a.add_patch(Rectangle((.2, Y), 3.4, Hh, fc=LIGHT, ec="#333"))
a.text(1.9, Y + Hh / 2, "평가 단위 이전의 자료", ha="center", va="center", fontsize=10)
a.add_patch(Rectangle((3.8, Y), 1.6, Hh, fc="#d9d9d9", ec="#333", hatch="///"))
a.add_patch(Rectangle((5.4, Y), 4.8, Hh, fc="white", ec="#333"))
a.text(4.6, Y + Hh + .04, "준비 20일", ha="center", fontsize=10)
a.text(9.2, Y + Hh + .04, "평가 60일", ha="center", fontsize=10, fontweight="bold")
a.annotate("", xy=(3.8, .74), xytext=(10.2, .74), arrowprops=dict(arrowstyle="<->", color="#333"))
a.text(7.0, .78, "평가 단위 80일: 이 80일 동안 매일 다음 날을 예측", ha="center", fontsize=10.5, fontweight="bold")
# 예시 예측일과 그 입력
d0 = 7.2
a.plot([d0, d0], [Y - .02, Y + Hh + .02], color=ACC, lw=2)
a.annotate("", xy=(d0, Y - .1), xytext=(1.2, Y - .1), arrowprops=dict(arrowstyle="-|>", color=ACC, lw=1.2))
a.text(3.4, Y - .19, "입력: 예측일 직전 21일 또는 252일 (평가 단위 이전의 자료까지 이어짐)", ha="center", fontsize=9.5, color=ACC)
a.text(d0, Y + Hh + .04, "예측일(예시)", ha="center", fontsize=9.5, color=ACC)
a.text(4.6, .06, "예측은 하되 채점하지 않음\n(보정 방법이 이탈 기록을 쌓는 기간)", ha="center", fontsize=9, color="#444")
a.text(8.9, .06, "보정 전·보정 후 구간을\n이 60일로 채점", ha="center", fontsize=9, color="#444")
fig.tight_layout(); fig.savefig(F + "fig3_2_평가단위.png"); plt.close()

# ---------------- 그림 3-4 합성 데이터의 특성 ----------------
B, S = 200, 69
d = G.base_draws(S)
sig = C.SIGMA * 100
L = C.LEVELS
t = np.arange(C.SIM_LEN - B)
cl_r, cl_o = G.gen_cluster(L["cluster_ab"]["L5"], d)
cl_sig = cl_o[B:, -1] / G.Z_Q[-1] * 100

def regime_sigma(par, d):
    r, o, st = G.gen_regime(par, d)
    dc, dt, k = par["dur_calm"], par["dur_turb"], par["vol_ratio"]
    pi_t = dt / (dc + dt); s_c = C.SIGMA / np.sqrt((1 - pi_t) + pi_t * k ** 2)
    return np.where(st == 1, k * s_c, s_c)[B:] * 100

rf_sig = regime_sigma(L["regime_freq"]["L5"], d)
rs_sig = regime_sigma(L["regime_size"]["L5"], d)

# 꼬리: 100개 시계열을 모두 모은 표준화 수익률 분포
z_all, t_all = [], []
for s in range(100):
    dd = G.base_draws(s)
    z_all.append(dd["z"][B:])
    t_all.append(G.gen_tail(L["tail_nu"]["L5"], dd)[0][B:] / C.SIGMA)
z_all, t_all = np.concatenate(z_all), np.concatenate(t_all)
p1, p5 = (np.abs(z_all) > 3).mean() * 100, (np.abs(t_all) > 3).mean() * 100

fig = plt.figure(figsize=(10, 11.5))
gs = fig.add_gridspec(4, 1, hspace=.55)
def line_panel(ax, y, ttl, step=False):
    ax.axhline(sig, color=MID, lw=1.6, ls="--", label=f"L1: 날마다 {sig:.2f}%로 일정")
    ax.plot(t, y, color=DARK, lw=1.2, label="L5 (장기 평균은 L1과 같음)", drawstyle="steps-post" if step else "default")
    ax.set_ylim(0, max(9, y.max() * 1.1)); ax.set_xlim(0, t[-1])
    ax.set_ylabel("그날의 변동(%)"); ax.set_title(ttl, loc="left", fontsize=11.5)
    ax.legend(loc="upper right", fontsize=9, frameon=False)
ax = fig.add_subplot(gs[0]); line_panel(ax, cl_sig, "(가) 변동성 군집: 변동이 서서히 오르내려, 큰 기간과 작은 기간이 각각 이어진다")
ax = fig.add_subplot(gs[1])
bins = np.linspace(-8, 8, 81)
ax.hist(z_all, bins=bins, density=True, histtype="step", color=MID, lw=1.6, ls="--", label=f"L1(정규분포): ±3 표준편차 밖 {p1:.2f}%")
ax.hist(t_all, bins=bins, density=True, histtype="step", color=DARK, lw=1.4, label=f"L5(t분포): ±3 표준편차 밖 {p5:.2f}%")
ax.set_yscale("log"); ax.set_ylim(1e-5, 1); ax.set_xlim(-8, 8)
ax.set_yticks([1, 1e-2, 1e-4]); ax.set_yticklabels(["1", "0.01", "0.0001"]); ax.minorticks_off()
for v in (-3, 3): ax.axvline(v, color=ACC, lw=.8)
ax.set_xlabel("하루 수익률 ÷ 표준편차"); ax.set_ylabel("밀도(로그 눈금)")
ax.set_title("(나) 두꺼운 꼬리: 변동의 크기는 같고, 양 끝(빨간 선 밖)의 극단값이 더 자주 나온다", loc="left", fontsize=11.5)
ax.legend(loc="upper right", fontsize=9, frameon=False)
ax = fig.add_subplot(gs[2]); line_panel(ax, rf_sig, "(다) 국면 전환 빈도: 변동이 두 수준(평온·격변) 사이를 갑자기, 자주 오간다", True)
ax.text(t[-1] - 2, rf_sig.min() - .55, f"평온 {rf_sig.min():.2f}%", ha="right", fontsize=9); ax.text(t[-1] - 2, rf_sig.max() + .25, f"격변 {rf_sig.max():.2f}%", ha="right", fontsize=9)
ax = fig.add_subplot(gs[3]); line_panel(ax, rs_sig, "(라) 국면 전환 크기: 두 수준(평온·격변)의 차이가 크다", True)
ax.text(t[-1] - 2, rs_sig.min() - .55, f"평온 {rs_sig.min():.2f}%", ha="right", fontsize=9); ax.text(t[-1] - 2, rs_sig.max() + .25, f"격변 {rs_sig.max():.2f}%", ha="right", fontsize=9)
ax.set_xlabel("날짜(일)")
fig.savefig(F + "fig3_4_합성특성.png", bbox_inches="tight"); plt.close()
print("tail %", round(p1, 2), round(p5, 2), "rf/rs levels", np.unique(rf_sig.round(2)), np.unique(rs_sig.round(2)))
