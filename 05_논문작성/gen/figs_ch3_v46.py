# -*- coding: utf-8 -*-
"""3장(v4.9) 그림 3-4: (나)의 가로축을 하루 수익률(%)로."""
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
    z_all.append(dd["z"][B:] * sig)
    t_all.append(G.gen_tail(L["tail_nu"]["L5"], dd)[0][B:] * 100)
z_all, t_all = np.concatenate(z_all), np.concatenate(t_all)
thr = 3 * sig
p1, p5 = (np.abs(z_all) > thr).mean() * 100, (np.abs(t_all) > thr).mean() * 100

fig = plt.figure(figsize=(10, 11.5))
gs = fig.add_gridspec(4, 1, hspace=.55)
def line_panel(ax, y, ttl, step=False):
    ax.axhline(sig, color=MID, lw=1.6, ls="--", label=f"L1: 날마다 {sig:.2f}%로 일정")
    ax.plot(t, y, color=DARK, lw=1.2, label="L5 (장기 평균은 L1과 같음)", drawstyle="steps-post" if step else "default")
    ax.set_ylim(0, max(9, y.max() * 1.1)); ax.set_xlim(0, t[-1])
    ax.set_ylabel("그날 수익률의\n표준편차(%)"); ax.set_title(ttl, loc="left", fontsize=11.5)
    ax.legend(loc="upper right", fontsize=9, frameon=False)
ax = fig.add_subplot(gs[0]); line_panel(ax, cl_sig, "(가) 변동성 군집: 변동이 서서히 오르내려, 큰 기간과 작은 기간이 각각 이어진다")
ax = fig.add_subplot(gs[1])
bins = np.linspace(-8 * sig, 8 * sig, 81)
ax.hist(z_all, bins=bins, density=True, histtype="step", color=MID, lw=1.6, ls="--", label=f"L1(정규분포): ±{thr:.2f}% 밖 {p1:.2f}%")
ax.hist(t_all, bins=bins, density=True, histtype="step", color=DARK, lw=1.4, label=f"L5(t분포): ±{thr:.2f}% 밖 {p5:.2f}%")
ax.set_yscale("log"); ax.set_ylim(1e-5, 1); ax.set_xlim(-8 * sig, 8 * sig)
ax.set_yticks([1, 1e-2, 1e-4]); ax.set_yticklabels(["1", "0.01", "0.0001"]); ax.minorticks_off()
for v in (-thr, thr): ax.axvline(v, color=ACC, lw=.8)
ax.set_xlabel("하루 수익률(%)"); ax.set_ylabel("밀도(로그 눈금)")
ax.set_title("(나) 두꺼운 꼬리: 변동의 크기는 같고, 양 끝(빨간 선 밖)의 극단값이 더 자주 나온다", loc="left", fontsize=11.5)
ax.legend(loc="upper right", fontsize=9, frameon=False)
ax = fig.add_subplot(gs[2]); line_panel(ax, rf_sig, "(다) 국면 전환 빈도: 변동이 두 수준(평온·격변) 사이를 갑자기, 자주 오간다", True)
ax.text(t[-1] - 2, rf_sig.min() - .55, f"평온 {rf_sig.min():.2f}%", ha="right", fontsize=9); ax.text(t[-1] - 2, rf_sig.max() + .25, f"격변 {rf_sig.max():.2f}%", ha="right", fontsize=9)
ax = fig.add_subplot(gs[3]); line_panel(ax, rs_sig, "(라) 국면 전환 크기: 두 수준(평온·격변)의 차이가 크다", True)
ax.text(t[-1] - 2, rs_sig.min() - .55, f"평온 {rs_sig.min():.2f}%", ha="right", fontsize=9); ax.text(t[-1] - 2, rs_sig.max() + .25, f"격변 {rs_sig.max():.2f}%", ha="right", fontsize=9)
ax.set_xlabel("날짜(일)")
fig.savefig(F + "fig3_4_합성특성_v2.png", bbox_inches="tight"); plt.close()
print("tail %", round(p1, 2), round(p5, 2), "rf/rs levels", np.unique(rf_sig.round(2)), np.unique(rs_sig.round(2)))
