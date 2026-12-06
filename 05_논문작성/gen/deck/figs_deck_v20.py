# -*- coding: utf-8 -*-
"""발표 v20 전용 개념 그림: TSFM이 다음 날 분위수를 내고, 0.1~0.9 사이가 80% 예측구간이 되는 모습(숫자 없는 도식).
실행: python3 gen/deck/figs_deck_v20.py (05_논문작성에서)"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import norm
import figstyle as S
S.apply(); S.OUT = pathlib.Path("발표/v20/figs")
rng = np.random.default_rng(3)
past = np.cumsum(rng.normal(0, 1, 30)) * 0.35
fig, ax = plt.subplots(figsize=(6.2, 3.2))
t = np.arange(30)
ax.plot(t, past, color=S.INK, lw=1.2)
ax.text(14.5, past.max() + 0.9, "입력: 과거 값", ha="center", color=S.MID, fontsize=S.FS)
x0, mu, sd = 45, past[-1], 0.9
from matplotlib.patches import FancyBboxPatch
ax.add_patch(FancyBboxPatch((32.5, mu - 0.9), 7, 1.8, boxstyle="round,pad=0.2", fc="white", ec=S.ACC2, lw=1.2))
ax.text(36, mu, "TSFM", ha="center", va="center", color=S.ACC2, fontsize=S.FS + 1, fontweight="bold")
ax.annotate("", xy=(32.2, mu), xytext=(29.8, past[-1]), arrowprops=dict(arrowstyle="->", color=S.MID, lw=1))
ax.annotate("", xy=(x0 - 0.8, mu), xytext=(39.9, mu), arrowprops=dict(arrowstyle="->", color=S.MID, lw=1))
y = np.linspace(mu - 3 * sd, mu + 3 * sd, 300); d = norm.pdf(y, mu, sd); d = d / d.max() * 5
ax.fill_betweenx(y, x0, x0 + d, color="#e6e6e6", lw=0)
for q in np.arange(1, 10) / 10:
    yq = norm.ppf(q, mu, sd); hl = q in (0.1, 0.9)
    ax.plot([x0, x0 + norm.pdf(yq, mu, sd) / norm.pdf(mu, mu, sd) * 5], [yq, yq], color=S.ACC2 if hl else S.MID, lw=1.6 if hl else 0.6)
lo, hi = norm.ppf(.1, mu, sd), norm.ppf(.9, mu, sd)
ax.annotate("", xy=(x0 + 6.2, lo), xytext=(x0 + 6.2, hi), arrowprops=dict(arrowstyle="<->", color=S.ACC2, lw=1.4))
ax.text(x0 + 6.8, mu, "80%\n예측구간", ha="left", va="center", color=S.ACC2, fontsize=S.FS, fontweight="bold")
ax.text(x0 - 0.4, hi, "0.9 분위수", ha="right", va="center", color=S.ACC2, fontsize=S.FS_SMALL)
ax.text(x0 - 0.4, lo, "0.1 분위수", ha="right", va="center", color=S.ACC2, fontsize=S.FS_SMALL)
ax.text(x0 + 2.5, mu + 3 * sd + 0.3, "출력: 다음 날 값의\n분위수 9개", ha="center", color=S.MID, fontsize=S.FS)
ax.set_xlim(-1, x0 + 13); ax.set_ylim(min(past.min(), lo) - 1.0, max(past.max(), mu + 3 * sd) + 1.6)
ax.set_xticks([]); ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.spines["bottom"].set_visible(False)
S.save(fig, "s_tsfm_구간.png"); print("ok")
