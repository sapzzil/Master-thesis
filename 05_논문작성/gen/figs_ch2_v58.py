# 2장 그림 2-1: 적응형 콘포멀 예측의 동작(예시). 실행: python3 gen/figs_ch2_v58.py (05_논문작성에서)
# (가) 하루의 콘포멀 점수와 구간 조정, (나) 가상 자료 80일에 실제 보정 코드와 같은 규칙을 적용
import math, bisect
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import koreanize_matplotlib  # noqa: F401
plt.rcParams["axes.unicode_minus"] = False

ALPHA, GAMMA, CLIP, WARM = 0.20, 0.05, (0.02, 0.50), 20  # config_v4와 같은 값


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


fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.0), gridspec_kw={"width_ratios": [1, 2.3]})

# (가) 하루의 점수와 조정
lo, hi, y = -1.0, 1.0, -1.5
ax1.plot([0, 0], [lo, hi], color="#7f8c99", lw=10, solid_capstyle="butt", label="모델의 80% 예측구간")
ax1.plot([0.55, 0.55], [lo - 0.4, hi + 0.4], color="#2f62b0", lw=4, solid_capstyle="butt", label="보정한 구간")
ax1.scatter([0], [y], color="#c0392b", zorder=5, s=40, label="실제값")
ax1.annotate("", xy=(-0.25, y), xytext=(-0.25, lo), arrowprops=dict(arrowstyle="<->", color="#c0392b"))
ax1.text(-0.3, (y + lo) / 2, "벗어난 거리", ha="right", va="center", color="#c0392b", fontsize=9.5)
ax1.annotate("", xy=(-0.75, hi), xytext=(-0.75, lo), arrowprops=dict(arrowstyle="<->", color="#555"))
ax1.text(-0.8, 0, "구간 폭", ha="right", va="center", color="#555", fontsize=9.5)
ax1.annotate("", xy=(0.85, hi + 0.4), xytext=(0.85, hi), arrowprops=dict(arrowstyle="<->", color="#2f62b0"))
ax1.text(0.9, hi + 0.2, "Q × 구간 폭", va="center", color="#2f62b0", fontsize=9.5)
ax1.annotate("", xy=(0.85, lo - 0.4), xytext=(0.85, lo), arrowprops=dict(arrowstyle="<->", color="#2f62b0"))
ax1.text(0.9, lo - 0.2, "Q × 구간 폭", va="center", color="#2f62b0", fontsize=9.5)
ax1.text(-1.75, -2.25, "점수 = 벗어난 거리 ÷ 구간 폭", fontsize=10)
ax1.set_xlim(-1.8, 1.9); ax1.set_ylim(-2.4, 1.9); ax1.set_xticks([]); ax1.set_yticks([])
for s in ("top", "right", "left", "bottom"): ax1.spines[s].set_visible(False)
ax1.set_title("(가) 하루의 점수와 구간 조정", fontsize=11, loc="left")
ax1.legend(loc="upper left", fontsize=8.5, frameon=False)

# (나) 가상 자료: 실제 표준편차가 모델이 가정한 값의 1.5배
rng = np.random.default_rng(7)
n = 80; y = rng.normal(0, 1.5, n)
lo = np.full(n, -1.2816); hi = np.full(n, 1.2816)
cl, ch = aci_cqr(lo, hi, y, WARM)
d = np.arange(1, n + 1); ev = d > WARM
ax2.axvspan(0.5, WARM + 0.5, color="#f1f2f4")
ax2.text(WARM / 2 + 0.5, 4.3, "초기화 기간", ha="center", fontsize=9, color="#6b7280")
ax2.fill_between(d, lo, hi, color="#c9ced6", alpha=0.8, step="mid", label="모델의 80% 예측구간")
ax2.step(d[ev], cl[ev], where="mid", color="#2f62b0", lw=1.6, label="보정한 구간")
ax2.step(d[ev], ch[ev], where="mid", color="#2f62b0", lw=1.6)
miss = ev & ((y < cl) | (y > ch))
ax2.scatter(d[~miss], y[~miss], s=12, color="#222", zorder=4, label="실제값")
ax2.scatter(d[miss], y[miss], s=22, color="#c0392b", zorder=5, label="보정한 구간 밖")
ax2.set_xlim(0.5, n + 0.5); ax2.set_ylim(-4.8, 4.8)
ax2.set_xlabel("날"); ax2.set_ylabel("로그수익률(표준화)")
ax2.set_title("(나) 80일 예시: 모델 구간이 지나치게 좁은 경우", fontsize=11, loc="left")
ax2.legend(loc="lower left", fontsize=8.5, ncol=4, frameon=False)
for s in ("top", "right"): ax2.spines[s].set_visible(False)
in_raw = np.mean((y[ev] >= lo[ev]) & (y[ev] <= hi[ev])) * 100
in_cal = np.mean((y[ev] >= cl[ev]) & (y[ev] <= ch[ev])) * 100
print(f"평가 60일: 모델 구간 {in_raw:.1f}%, 보정 구간 {in_cal:.1f}%")
fig.tight_layout()
fig.savefig("figs/v5/fig2_1_적응형콘포멀.png", dpi=200)
