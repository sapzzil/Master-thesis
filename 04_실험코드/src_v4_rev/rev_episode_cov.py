"""80일 묶음(평가 60일)마다 포함률을 계산해 방식별 분포를 그린다. 입력: rev_calibrate.py 행 단위 출력"""
import sys, glob, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
ROWS, OUT, FIG = sys.argv[1:4]
V = ["raw", "cqr_split", "cqrr_split", "cqr_online", "cqrr_online", "cqr_aci", "cqrr_aci"]
TS = ("chronos_t5_base", "chronos2", "timesfm25", "moirai2")
res = []
for f in sorted(glob.glob(f"{ROWS}/*.parquet")):
    if not f.split("/")[-1].startswith(TS): continue
    d = pd.read_parquet(f); d = d[d.scored]
    for v in V:
        c = ((d.y >= d[v + "_lo"]) & (d.y <= d[v + "_hi"])).groupby([d.dataset, d.scenario, d.unit, d.episode]).mean() * 100
        c = c.rename("cov").reset_index(); c["variant"] = v; c["model"] = d.model.iloc[0]; c["L"] = d.L.iloc[0]; c["input"] = d.input.iloc[0]
        res.append(c)
r = pd.concat(res); r.to_csv(OUT, index=False)
print(r.groupby(["dataset", "variant"])["cov"].describe(percentiles=[.05, .95]).round(1))

for f in fm.findSystemFonts():
    if "NotoSansCJK-Regular" in f: fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "axes.unicode_minus": False, "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200})
G = [("보정 전", [("raw", None)]), ("분할 방식\n(처음 20일로 고정)", [("cqr_split", 0), ("cqrr_split", 1)]),
     ("순차 방식\n(매일 기록 추가)", [("cqr_online", 0), ("cqrr_online", 1)]), ("순차 방식 + ACI", [("cqr_aci", 0), ("cqrr_aci", 1)])]
CC = {None: "#9a9a9a", 0: "#8fb3d9", 1: "#1f5fa8"}
rng = np.random.default_rng(0)
fig, axs = plt.subplots(1, 2, figsize=(12.5, 5), sharey=True)
for ax, ds, ttl in [(axs[0], "real", "실제 주식"), (axs[1], "synth", "합성 데이터")]:
    x0 = r[r.dataset == ds]
    ax.axhspan(78, 82, color="#e9edf2", zorder=0); ax.axhline(80, color="#777", lw=.8)
    for i, (_, vs) in enumerate(G):
        for v, nz in vs:
            x = x0[x0.variant == v]; off = 0 if nz is None else (-.2 if nz == 0 else .2)
            ax.scatter(i + off + rng.uniform(-.14, .14, len(x)), x["cov"] + rng.uniform(-.83, .83, len(x)), s=2,
                       color=CC[nz], alpha=.12 if ds == "real" else .04, lw=0, rasterized=True)
            m = x.groupby(["model", "L", "input"])["cov"].mean()
            ax.scatter(i + off + rng.uniform(-.1, .1, len(m)), m, s=16, color="black" if nz != 0 else "#333", marker="_" if False else "o",
                       edgecolor="white", lw=.4, zorder=3)
            lo, hi = np.percentile(x["cov"], [5, 95])
            ax.plot([i + off + .17] * 2, [lo, hi], color=CC[nz], lw=2.2, zorder=2)
    ax.set_xticks(range(len(G))); ax.set_xticklabels([g for g, _ in G], fontsize=9); ax.set_title(ttl)
    for b in (.5, 1.5, 2.5): ax.axvline(b, color="#ddd", lw=.8)
axs[0].set_ylabel("포함률 (%)"); axs[0].set_ylim(30, 101)
for nz, nm in [(0, "CQR (폭 정규화 없음)"), (1, "CQR-r (폭 정규화)")]: axs[0].scatter([], [], color=CC[nz], s=25, label=nm)
axs[0].scatter([], [], color="black", s=16, label="TSFM 설정(16개)별 전체 포함률"); axs[0].plot([], [], color="#555", lw=2.2, label="옅은 점의 5~95% 범위")
axs[0].legend(frameon=False, fontsize=8, loc="lower left")
fig.suptitle("그림 A. 보정 방식별 포함률: 옅은 점 = 80일 묶음 하나(평가 60일), 검은 점 = TSFM 설정 하나의 전체", x=.01, ha="left", fontsize=11)
fig.tight_layout(); fig.savefig(FIG); plt.close()
