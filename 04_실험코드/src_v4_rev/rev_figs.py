"""심사 의견용 추가 분석 그림 초안 (results_v4_rev CSV만 사용)"""
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
R = sys.argv[1]; O = sys.argv[2]
for f in fm.findSystemFonts():
    if "NotoSansCJK-Regular" in f: fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "axes.unicode_minus": False, "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200})
T = ["chronos_t5_base", "chronos2", "timesfm25", "moirai2"]
MN = {"chronos_t5_base": "Chronos-T5", "chronos2": "Chronos-2", "timesfm25": "TimesFM 2.5", "moirai2": "Moirai 2"}
MC = {"chronos_t5_base": "#2a6f97", "chronos2": "#e07a1f", "timesfm25": "#3a9d5d", "moirai2": "#8e5ea2"}
GRAY, BLUE, ORANGE, BAND = "#9a9a9a", "#1f5fa8", "#d9822b", "#e9edf2"
lab = lambda r: f"{MN[r.model]} L{r.L} {'가격' if r.input=='price' else '수익률'}"

# 1. ablation: 갱신 방식(묶음) × 정규화 유무(색)
G = [("보정 전", [("raw", None)]), ("기록 20일 고정", [("cqr_split", 0), ("cqrr_split", 1)]),
     ("기록 매일 추가", [("cqr_online", 0), ("cqrr_online", 1)]), ("매일 추가 + ACI", [("cqr_aci", 0), ("cqrr_aci", 1)])]
CC = {None: GRAY, 0: "#8fb3d9", 1: BLUE}
fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
rng = np.random.default_rng(0)
for ax, f, ttl in [(axs[0], "A_real.csv", "실제 주식"), (axs[1], "A_synth.csv", "합성 데이터")]:
    d = pd.read_csv(f"{R}/{f}"); d = d[d.model.isin(T)]
    ax.axhspan(-2, 2, color=BAND, zorder=0); ax.axhline(0, color="#777", lw=.8)
    for i, (gname, vs) in enumerate(G):
        for v, nz in vs:
            x = d[d.variant == v]; off = 0 if nz is None else (-.19 if nz == 0 else .19)
            big = len(x) > 50
            ax.scatter(i + off + rng.uniform(-.13, .13, len(x)), x.err_pp, s=8 if big else 20, color=CC[nz], alpha=.6 if big else .9, lw=0)
    ax.set_xticks(range(len(G))); ax.set_xticklabels([g for g, _ in G], fontsize=9); ax.set_title(ttl)
    for bnd in (.5, 1.5, 2.5): ax.axvline(bnd, color="#ddd", lw=.8)
axs[0].set_ylabel("포함률 오차 (%p, 목표 80%)"); axs[0].set_ylim(-6.5, 9)
for nz, nm in [(0, "CQR (폭 정규화 없음)"), (1, "CQR-r (폭 정규화)")]: axs[0].scatter([], [], color=CC[nz], label=nm, s=25)
axs[0].legend(frameon=False, fontsize=8.5, loc="upper right")
axs[1].text(3.45, 2.15, "허용 범위 ±2%p", fontsize=8, color="#666", ha="right")
fig.suptitle("그림 A. 보정 방식별 포함률 오차 (점 하나 = 조건 하나)", x=.01, ha="left", fontsize=11)
fig.tight_layout(); fig.savefig(f"{O}/A_ablation.png"); plt.close()

# 2. 폭 vs 구간점수
d = pd.read_csv(f"{R}/A_real.csv"); d = d[d.model.isin(T) & (d.variant == "cqrr_aci")]
fig, ax = plt.subplots(figsize=(6.2, 4.8))
ax.axvline(1, color="#888", lw=.8); ax.axhline(1, color="#888", lw=.8)
for m in T:
    for inp, mk in [("return", "o"), ("price", "^")]:
        x = d[(d.model == m) & (d.input == inp)]
        ax.scatter(x.width_ratio, x.is_ratio, marker=mk, s=55, color=MC[m], label=f"{MN[m]} {'수익률' if inp=='return' else '가격'}", edgecolor="white", lw=.6)
ax.set_xlabel("구간 폭 비율 (보정 후 ÷ 보정 전)"); ax.set_ylabel("interval score 비율 (보정 후 ÷ 보정 전)\n1보다 크면 보정 뒤 나빠짐")
ax.legend(fontsize=7.5, ncol=2, frameon=False, loc="upper left")
ax.set_title("그림 B. 실제 주식: 보정 뒤 폭과 interval score 변화 (CQR-r+ACI)", loc="left", fontsize=10.5)
fig.tight_layout(); fig.savefig(f"{O}/B_width_is.png"); plt.close()

# 3. 기준 모형 비교
c = pd.read_csv(f"{R}/C_real_vs_baselines.csv"); c = c[c.variant.isin(["raw", "cqrr_aci"])]
fig, axs = plt.subplots(1, 2, figsize=(12, 6), gridspec_kw={"width_ratios": [16, 8]})
for ax, ref, ttl in [(axs[0], "rw", "보정한 RW와 비교 (같은 L)"), (axs[1], "garch_t", "보정한 GARCH-t와 비교 (L252)")]:
    x = c[c.ref == ref].copy(); x["lab"] = x.apply(lab, axis=1)
    order = x[x.variant == "cqrr_aci"].sort_values("impr_pct").lab.tolist()
    ax.axvline(0, color="#555", lw=.9)
    for j, l in enumerate(order):
        r0 = x[(x.lab == l) & (x.variant == "raw")].iloc[0]; r1 = x[(x.lab == l) & (x.variant == "cqrr_aci")].iloc[0]
        ax.annotate("", xy=(r1.impr_pct, j), xytext=(r0.impr_pct, j), arrowprops=dict(arrowstyle="->", color="#bbb", lw=1))
        for r, col in [(r0, GRAY), (r1, BLUE)]:
            sig = r.p_holm < .05
            ax.scatter(r.impr_pct, j, s=45, color=col if sig else "white", edgecolor=col, lw=1.4, zorder=3)
    ax.set_yticks(range(len(order))); ax.set_yticklabels(order, fontsize=8.5); ax.set_title(ttl, fontsize=10)
    ax.set_xlabel("TSFM 개선률 (%)\n← 기준 모형이 나음 | TSFM이 나음 →")
axs[0].scatter([], [], color=GRAY, label="보정 전"); axs[0].scatter([], [], color=BLUE, label="보정 후 (둘 다 같은 보정)")
axs[0].scatter([], [], color="white", edgecolor="#555", label="속 빈 점: 유의하지 않음 (Holm 5%)")
fig.legend(*axs[0].get_legend_handles_labels(), fontsize=8.5, frameon=False, loc="upper right", ncol=3)
fig.suptitle("그림 C. 실제 주식: 보정 전후 TSFM과 기준 모형의 interval score 비교", x=.01, ha="left", fontsize=11)
fig.tight_layout(); fig.savefig(f"{O}/C_baselines.png"); plt.close()

# 4. 국면
q = pd.read_csv(f"{R}/D_real_vol_quintile.csv"); q = q[q.model.isin(T) & (q.scheme == "평가단위")]
s = pd.read_csv(f"{R}/D_synth_true_regime.csv")
fig, axs = plt.subplots(1, 3, figsize=(14, 4.4), gridspec_kw={"width_ratios": [1, 1, 2]})
xs = np.arange(1, 6)
for ax, L in [(axs[0], 21), (axs[1], 252)]:
    ax.axhspan(78, 82, color=BAND, zorder=0)
    for v, col, nm in [("raw", GRAY, "보정 전"), ("cqrr_aci", BLUE, "보정 후")]:
        x = q[(q.L == L) & (q.variant == v)][[f"cov_q{i}" for i in xs]].values
        for row in x: ax.plot(xs, row, color=col, alpha=.25, lw=.8)
        ax.plot(xs, x.mean(0), color=col, lw=2.4, marker="o", label=nm)
    ax.set_xticks(xs); ax.set_xticklabels(["Q1\n조용", "Q2", "Q3", "Q4", "Q5\n거침"]); ax.set_ylim(64, 94)
    ax.set_title(f"실제 주식 L{L}: 변동성 분위별 포함률", fontsize=10)
axs[0].set_ylabel("포함률 (%)"); axs[0].legend(frameon=False, fontsize=8)
ax = axs[2]; sc = ["RF_L2", "RF_L3", "RF_L4", "RF_L5", "RS_L2", "RS_L3", "RS_L4", "RS_L5"]; w = .2
items = [("raw", T, GRAY, "TSFM 보정 전"), ("cqrr_aci", T, BLUE, "TSFM 보정 후"), ("cqrr_aci", ["oracle"], "#222", "오라클 보정 후")]
for k, (v, ms, col, nm) in enumerate(items):
    y = [s[(s.scenario == z) & (s.variant == v) & s.model.isin(ms)].cov_turb.mean() for z in sc]
    ax.bar(np.arange(8) + (k - 1) * w, y, w, color=col, label=nm)
ax.axhline(80, color="#c0392b", lw=1, ls="--"); ax.set_ylim(40, 96)
ax.set_xticks(range(8)); ax.set_xticklabels(sc, fontsize=8.5); ax.set_ylabel("급변 국면 포함률 (%)")
ax.set_title("합성 데이터: 실제 급변 국면에서의 포함률 (빨간 선 = 목표 80%)", fontsize=10); ax.legend(frameon=False, fontsize=8, ncol=3, loc="upper right")
fig.suptitle("그림 D. 국면별 포함률: 실제 주식은 보정 뒤 평평해지지만, 합성의 급변 국면은 오라클까지 낮게 남음", x=.01, ha="left", fontsize=11)
fig.tight_layout(); fig.savefig(f"{O}/D_regime.png"); plt.close()

# 5. 위아래
d = pd.read_csv(f"{R}/A_real.csv"); d = d[d.model.isin(T)]
fig, ax = plt.subplots(figsize=(6.4, 5.4))
ax.plot([4, 15], [4, 15], color="#ccc", lw=.8, ls=":"); ax.axvline(10, color="#888", lw=.7); ax.axhline(10, color="#888", lw=.7)
for v, col, nm in [("raw", GRAY, "보정 전"), ("cqrr_aci", BLUE, "보정 후 (위아래 함께)"), ("cqrr_aci_asym", ORANGE, "보정 후 (위아래 따로)")]:
    x = d[d.variant == v]
    ax.scatter(x.below_pct, x.above_pct, s=40, color=col, label=f"{nm}  폭 {x.width_ratio.min():.2f}~{x.width_ratio.max():.2f}배, IS {x.is_ratio.min():.2f}~{x.is_ratio.max():.2f}배" if v != "raw" else nm, edgecolor="white", lw=.5)
ax.set_xlabel("하방 이탈률 (%)  — 실제값이 구간 아래"); ax.set_ylabel("상방 이탈률 (%)  — 실제값이 구간 위")
ax.set_xlim(4.5, 14.5); ax.set_ylim(4.5, 14.5); ax.text(10.1, 4.8, "목표 10%", fontsize=8, color="#666")
ax.legend(frameon=False, fontsize=7.8, loc="upper left")
ax.set_title("그림 E. 실제 주식 TSFM 16개 조건의 위아래 이탈률", loc="left", fontsize=10.5)
fig.tight_layout(); fig.savefig(f"{O}/E_tails.png"); plt.close()
print("ok")
