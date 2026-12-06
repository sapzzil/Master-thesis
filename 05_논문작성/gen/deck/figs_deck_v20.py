# -*- coding: utf-8 -*-
"""발표 v20 전용 개념 그림(숫자는 설명용 예시).
s_tsfm_분포.png: TSFM이 내는 다음 날 분위수 9개와 80% 예측구간.
s_캘리브레이션.png: 날마다의 80% 예측구간과 실제값, 들어간 비율과 캘리브레이션 오차.
실행: python3 gen/deck/figs_deck_v20.py (05_논문작성에서)"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import norm
import figstyle as S
S.apply(); S.OUT = pathlib.Path("발표/v20/figs")

# 1) 분포와 80% 예측구간(가로: 값, 세로: 밀도)
fig, ax = plt.subplots(figsize=(3.6, 2.5))
x = np.linspace(-3, 3, 300); d = norm.pdf(x)
ax.fill_between(x, 0, d, color="#e6e6e6", lw=0)
ax.plot(x, d, color=S.MID, lw=0.8)
for q in np.arange(1, 10) / 10:
    xq = norm.ppf(q); hl = q in (0.1, 0.9)
    ax.plot([xq, xq], [0, norm.pdf(xq)], color=S.ACC2 if hl else S.MID, lw=1.6 if hl else 0.6)
lo, hi = norm.ppf(.1), norm.ppf(.9)
ax.annotate("", xy=(lo, -0.06), xytext=(hi, -0.06), arrowprops=dict(arrowstyle="<->", color=S.ACC2, lw=1.4))
ax.text(0, -0.12, "80% 예측구간", ha="center", va="top", color=S.ACC2, fontsize=S.FS, fontweight="bold")
ax.text(lo, norm.pdf(lo) + 0.02, "0.1\n분위수", ha="center", va="bottom", color=S.ACC2, fontsize=S.FS_SMALL)
ax.text(hi, norm.pdf(hi) + 0.02, "0.9\n분위수", ha="center", va="bottom", color=S.ACC2, fontsize=S.FS_SMALL)
ax.set_title("TSFM의 출력: 다음 날 값의 분위수 9개", loc="center", fontsize=S.FS)
ax.set_xlim(-3.1, 3.1); ax.set_ylim(-0.24, 0.45); ax.axis("off")
S.save(fig, "s_tsfm_분포.png")

# 2) 캘리브레이션 오차: 20일 중 14일 들어감(예시)
rng = np.random.default_rng(7)
n = 20; out = {2, 5, 9, 13, 16, 18}
fig, ax = plt.subplots(figsize=(6.2, 2.6))
for i in range(n):
    c = rng.normal(0, .15); w = 1.0 + rng.normal(0, .08)
    ax.plot([i, i], [c - w, c + w], color="#a9bfe3", lw=6, solid_capstyle="butt", zorder=1)
    if i in out:
        yv = c + (w + 0.25 + abs(rng.normal(0, .3))) * (1 if i % 2 else -1); col = S.ACC
    else:
        yv = c + rng.uniform(-.8, .8) * w; col = S.INK
    ax.plot(i, yv, "o", color=col, ms=4.5, zorder=3)
ax.set_xticks([0, 4, 9, 14, 19], ["1일", "5일", "10일", "15일", "20일"]); ax.set_yticks([])
ax.spines["left"].set_visible(False); ax.set_xlim(-0.8, n - 0.2)
ax.set_title("예: 20일 가운데 14일 들어감 → 비율 70% → 캘리브레이션 오차 70% − 80% = −10%p", loc="left", fontsize=S.FS)
from matplotlib.lines import Line2D
fig.legend(handles=[Line2D([], [], color="#a9bfe3", lw=6, label="날마다의 80% 예측구간"), Line2D([], [], marker="o", color=S.INK, ls="", label="구간 안의 실제값"),
                   Line2D([], [], marker="o", color=S.ACC, ls="", label="구간 밖의 실제값")], loc="outside lower center", ncol=3)
S.save(fig, "s_캘리브레이션.png")
print("ok")
