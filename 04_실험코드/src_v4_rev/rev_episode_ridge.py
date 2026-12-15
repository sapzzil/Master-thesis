"""80일 묶음(평가 60일)별 포함률의 분포를 방식별로 겹쳐 그림. 입력: A_episode_cov.csv"""
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from scipy.stats import binom
CSV, FIG = sys.argv[1:3]
for f in fm.findSystemFonts():
    if "NotoSansCJK-Regular" in f: fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "axes.unicode_minus": False, "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "savefig.dpi": 200})
r = pd.read_csv(CSV)
ROWS = [("보정 전", [("raw", "#8a8a8a", "")]),
        ("분할 방식\n(처음 20일 고정)", [("cqr_split", "#8fb3d9", "CQR"), ("cqrr_split", "#1f5fa8", "CQR-r")]),
        ("순차 방식\n(매일 기록 추가)", [("cqr_online", "#8fb3d9", "CQR"), ("cqrr_online", "#1f5fa8", "CQR-r")]),
        ("순차 방식 + ACI", [("cqr_aci", "#8fb3d9", "CQR"), ("cqrr_aci", "#1f5fa8", "CQR-r")])]
k = np.arange(61); xs = k / 60 * 100; ref = binom.pmf(k, 60, .8)
fig, axs = plt.subplots(len(ROWS), 2, figsize=(11.5, 7.6), sharex=True, sharey=True)
for j, (ds, ttl) in enumerate([("real", "실제 주식 (묶음 4,720개)"), ("synth", "합성 데이터 (묶음 27,200개)")]):
    for i, (nm, vs) in enumerate(ROWS):
        ax = axs[i, j]; ax.axvspan(76.7, 83.3, color="#eef1f5", zorder=0); ax.axvline(80, color="#777", lw=.8)
        ax.plot(xs, ref, color="#c0392b", lw=1, ls="--", zorder=4)
        for v, col, lab in vs:
            c = np.rint(r[(r.dataset == ds) & (r.variant == v)]["cov"] * .6).astype(int)
            p = np.bincount(c, minlength=61)[:61] / len(c)
            ax.fill_between(xs, p, step="mid", color=col, alpha=.35 if lab != "CQR-r" else .5, lw=0)
            ax.step(xs, p, where="mid", color=col, lw=1.2, label=lab or None)
            q = np.mean((c >= 46) & (c <= 50)) * 100
            ax.text(31, ax.get_ylim()[1] if False else .27 - (.06 if lab == "CQR-r" else 0), f"{lab+' ' if lab else ''}76.7~83.3%: {q:.0f}%",
                    fontsize=8, color=col if lab else "#555")
        if j == 0: ax.set_ylabel(nm, rotation=0, ha="right", va="center", fontsize=9.5)
        ax.set_yticks([])
        if i == 0: ax.set_title(ttl, fontsize=10.5)
axs[0, 0].set_ylim(0, .32); axs[-1, 0].set_xlim(30, 100)
for ax in axs[-1]: ax.set_xlabel("80일 묶음(평가 60일)의 포함률 (%)")
h = [plt.Line2D([], [], color="#8fb3d9", lw=4), plt.Line2D([], [], color="#1f5fa8", lw=4), plt.Line2D([], [], color="#c0392b", ls="--")]
fig.legend(h, ["CQR (폭 정규화 없음)", "CQR-r (폭 정규화)", "구간이 정확히 맞고 날마다 독립일 때 우연히 생기는 분포"], loc="upper right", ncol=3, frameon=False, fontsize=8.5)
fig.suptitle("그림 A. 60일마다 끊어 본 포함률의 분포", x=.01, ha="left", fontsize=11)
fig.tight_layout(rect=(0, 0, 1, .97)); fig.savefig(FIG); plt.close()
