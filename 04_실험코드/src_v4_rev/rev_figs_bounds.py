"""구간 위·아래 끝이 보정으로 얼마나 움직이는지 (행 단위 결과 필요: rev_calibrate.py 출력)"""
import sys, glob, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
ROWS, CUTS, O = sys.argv[1], sys.argv[2], sys.argv[3]
for f in fm.findSystemFonts():
    if "NotoSansCJK-Regular" in f: fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "axes.unicode_minus": False, "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200})
GRAY, BLUE, ORANGE, RED = "#9a9a9a", "#1f5fa8", "#d9822b", "#c0392b"
MN = {"chronos_t5_base": "Chronos-T5", "chronos2": "Chronos-2", "timesfm25": "TimesFM 2.5", "moirai2": "Moirai 2"}

# F. 한 종목·한 묶음의 날짜별 구간
d = pd.read_parquet(f"{ROWS}/chronos2__L252_return__real.parquet")
e = d[(d.unit == "005930") & (d.episode == 10)].sort_values("day").copy()
e[["y", "raw_lo", "raw_hi", "cqrr_aci_lo", "cqrr_aci_hi", "cqrr_aci_asym_lo", "cqrr_aci_asym_hi"]] *= 100
fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 6.6), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
t = e.date
a1.fill_between(t, e.raw_lo, e.raw_hi, color=GRAY, alpha=.35, step="mid", label="보정 전 구간", lw=0)
a1.plot(t, e.cqrr_aci_lo, color=BLUE, lw=1.4, drawstyle="steps-mid", label="보정 후 구간 (위아래 함께)")
a1.plot(t, e.cqrr_aci_hi, color=BLUE, lw=1.4, drawstyle="steps-mid")
s = e[e.scored]; out = (s.y < s.cqrr_aci_lo) | (s.y > s.cqrr_aci_hi)
a1.scatter(e.date, e.y, s=12, color="#333", zorder=3, label="실제 수익률")
a1.scatter(s.date[out], s.y[out], s=26, color=RED, zorder=4, label="보정 후 구간 밖")
w0 = e[~e.scored].date.max()
for a in (a1, a2): a.axvspan(e.date.min(), w0, color="#f3f3f3", zorder=0)
a1.text(e.date.min(), a1.get_ylim()[1] * .92, " 처음 20일: 기록만 쌓음(보정 없음)", fontsize=8, color="#666")
a1.set_ylabel("일간 수익률 (%)"); a1.legend(fontsize=8, frameon=False, ncol=2, loc="lower left")
a1.set_title("그림 F. 삼성전자 2020년 1~4월, Chronos-2 (L252, 수익률 입력): 날짜별 구간", loc="left", fontsize=10.5)
a2.axhline(0, color="#555", lw=.8)
a2.plot(t, e.raw_lo - e.cqrr_aci_lo, color=BLUE, lw=1.6, drawstyle="steps-mid", label="위아래 함께: 아래 끝·위 끝 같은 양")
a2.plot(t, e.raw_lo - e.cqrr_aci_asym_lo, color=ORANGE, lw=1.3, ls="--", drawstyle="steps-mid", label="위아래 따로: 아래 끝")
a2.plot(t, e.cqrr_aci_asym_hi - e.raw_hi, color=ORANGE, lw=1.3, drawstyle="steps-mid", label="위아래 따로: 위 끝")
a2.set_ylabel("바깥으로 넓힌 양 (%p)", fontsize=9); a2.legend(fontsize=8, frameon=False, ncol=3, loc="upper left")
a2.text(e.date.max(), a2.get_ylim()[0], "0보다 아래 = 안쪽으로 좁힘 ", fontsize=8, color="#666", ha="right", va="bottom")
fig.tight_layout(); fig.savefig(f"{O}/F_example.png"); plt.close()

# G. 전체 실제 주식 TSFM: 변동성 분위별 아래 끝·위 끝 이동 (보정 전 폭 대비 %)
cuts = pd.read_csv(CUTS); edges = [cuts["min"].iloc[0] - 1] + cuts["max"].tolist(); edges[-1] += 1
res = []
for f in glob.glob(f"{ROWS}/*__real.parquet"):
    d = pd.read_parquet(f)
    if d.model.iloc[0] not in MN: continue
    vol = d.assign(m=d.date.dt.to_period("M")).groupby(["unit", "m"]).y.transform("std") * 100
    d = d.assign(q=pd.cut(vol, edges, labels=[1, 2, 3, 4, 5]))[lambda x: x.scored]
    w = d.raw_hi - d.raw_lo
    for v in ["cqrr_aci", "cqrr_aci_asym"]:
        x = pd.DataFrame({"q": d.q, "lo": (d.raw_lo - d[f"{v}_lo"]) / w * 100, "hi": (d[f"{v}_hi"] - d.raw_hi) / w * 100})
        g = x.groupby("q", observed=True).agg(lo=("lo", "median"), hi=("hi", "median"), wid=("lo", lambda s: (s > 0).mean() * 100))
        g["v"] = v; g["cond"] = f.split("/")[-1]; res.append(g.reset_index())
r = pd.concat(res); r.to_csv(f"{O}/../G_bounds_by_quintile.csv", index=False)
fig, axs = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
for ax, v, ttl in [(axs[0], "cqrr_aci", "위아래 함께 (논문 방법)"), (axs[1], "cqrr_aci_asym", "위아래 따로")]:
    x = r[r.v == v]; ax.axhline(0, color="#555", lw=.8)
    for side, col, ls, nm in [("lo", ORANGE if v != "cqrr_aci" else BLUE, "--", "아래 끝" + (" = 위 끝 (두 선 겹침)" if v == "cqrr_aci" else "")), ("hi", ORANGE if v != "cqrr_aci" else BLUE, "-", "위 끝")]:
        for c in x.cond.unique():
            y = x[x.cond == c].sort_values("q"); ax.plot(y.q.astype(int), y[side], color=col, alpha=.15, lw=.8, ls=ls)
        m = x.groupby("q", observed=True)[side].median()
        ax.plot(m.index.astype(int), m.values, color=col, lw=2.4, ls=ls, marker="o", label=f"{nm} (16개 조건 중앙값)")
    ax.set_xticks(range(1, 6)); ax.set_xticklabels(["Q1\n조용", "Q2", "Q3", "Q4", "Q5\n거침"]); ax.set_title(ttl, fontsize=10)
    ax.legend(fontsize=8, frameon=False)
axs[0].set_ylabel("바깥으로 넓힌 양 (보정 전 폭 대비 %)", fontsize=9)
fig.suptitle("그림 G. 실제 주식 TSFM: 변동성 분위별로 구간 끝이 얼마나 넓혀지고 좁혀지나", x=.01, ha="left", fontsize=11)
fig.tight_layout(); fig.savefig(f"{O}/G_bounds_quintile.png"); plt.close()
print(r.groupby(["v", "q"], observed=True)[["lo", "hi", "wid"]].median().round(1))
