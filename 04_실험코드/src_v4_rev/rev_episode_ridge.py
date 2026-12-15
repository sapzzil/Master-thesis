"""80일 묶음(평가 60일)별 포함률의 분포를 방식별로 겹쳐 그림. 입력: A_episode_cov.csv"""
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from scipy.stats import norm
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
k = np.arange(61); xs = k / 60 * 100; SD = (0.8 * 0.2 / 60) ** .5 * 100; ref = norm.pdf(xs, 80, SD) * (100 / 60)  # 칸 너비(1/60)에 맞춘 정규분포
fig, axs = plt.subplots(len(ROWS), 1, figsize=(8.2, 8.2), sharex=True, sharey=True); axs = axs.reshape(-1, 1)
for j, (ds, ttl) in enumerate([("real", "")]):
    for i, (nm, vs) in enumerate(ROWS):
        ax = axs[i, j]; ax.axvspan(76.7, 83.3, color="#eef1f5", zorder=0); ax.axvline(80, color="#777", lw=.8); ax.axhline(0, color="#333", lw=.8)
        for v, col, lab in vs:
            sgn = -1 if lab == "CQR-r" else 1
            c = np.clip(np.rint(r[(r.dataset == ds) & (r.variant == v)]["cov"] * .6).astype(int), 30, 60)
            p = np.bincount(c, minlength=61)[:61] / len(c)
            ax.fill_between(xs, sgn * p, step="mid", color=col, alpha=.75, lw=0)
            ax.plot(xs, sgn * ref, color="#c0392b", lw=1, ls="--", zorder=4)
            q = np.mean((c >= 46) & (c <= 50)) * 100
            ax.text(51, sgn * .2, f"{lab or '보정 전'}: 76.7~83.3% 안 {q:.0f}%", fontsize=8, color="#333", va="center")
        if j == 0: ax.set_ylabel(nm, rotation=0, ha="right", va="center", fontsize=9.5)
        ax.set_yticks([])
        if i == 0: ax.set_title(ttl, fontsize=10.5)
axs[0, 0].set_ylim(-.37, .37); axs[-1, 0].set_xlim(49, 100)
for ax in axs[-1]: ax.set_xlabel("평가 기간 60일 동안 실제값이 구간 안에 든 날의 비율 (%)")
h = [plt.Line2D([], [], color="#8a8a8a", lw=6), plt.Line2D([], [], color="#8fb3d9", lw=6), plt.Line2D([], [], color="#1f5fa8", lw=6), plt.Line2D([], [], color="#c0392b", ls="--")]
fig.legend(h, ["보정 전", "CQR, 폭 정규화 없음 (가로선 위)", "CQR-r, 폭 정규화 (가로선 아래)", "구간이 정확할 때 기대되는 분포 (정규분포, 평균 80%, 표준편차 5.2%p)"], loc="upper left", bbox_to_anchor=(0.01, 0.935), ncol=2, frameon=False, fontsize=8.5)
fig.suptitle("그림 A. 실제 주식 평가 기간(60일)별 포함률의 분포 (평가 기간 4,720개)\n세로 높이 = 그 포함률이 나온 평가 기간의 비율, 50% 미만은 왼쪽 끝 칸에 합침", x=.01, ha="left", fontsize=11, va="top", y=.995)
fig.tight_layout(rect=(0, 0, 1, .88)); fig.savefig(FIG); plt.close()
