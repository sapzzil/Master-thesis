# -*- coding: utf-8 -*-
"""발표 v19 전용 그림(3쪽 구간 예시). 서식은 gen/figstyle.py. 실행: python3 gen/deck/figs_deck_v19.py (05_논문작성에서)"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import norm
import figstyle as S
S.apply(); S.OUT = pathlib.Path("발표/v19/figs")
x = np.linspace(-4, 4, 600); y = norm.pdf(x)
cases = [(0.64, "구간이 너무 좁을 때"), (1.2816, "구간이 맞을 때"), (2.56, "구간이 너무 넓을 때")]
fig, axs = plt.subplots(1, 3, figsize=(S.W * 1.6, 2.4), sharey=True)
for ax, (k, t) in zip(axs, cases):
    cov = (norm.cdf(k) - norm.cdf(-k)) * 100
    ax.plot(x, y, color=S.INK, lw=1.1)
    m = (x >= -k) & (x <= k)
    ax.fill_between(x[m], 0, y[m], color="#a9bfe3")
    ax.set_title(f"{t}\n실제값이 들어가는 비율 {cov:.0f}%", loc="center", fontsize=S.FS_TITLE + 1)
    ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.set_xticks([0], ["0"]); ax.set_ylim(0, .46)
S.save(fig, "s03_구간예시.png")
print("ok")
