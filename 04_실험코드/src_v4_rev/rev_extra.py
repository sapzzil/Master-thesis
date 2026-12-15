"""심사 질문 보완: (A) 군집 시나리오의 실제 변동성 5분위별 포함률, (B) 합성 상·하방 이탈률 정리, (C) 실제 주식 상·하방 이탈률 검정"""
import sys, glob, pathlib, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rev_analysis as R
ROWS, SYN, OUT = map(pathlib.Path, sys.argv[1:4])
TS = ("chronos_t5_base", "chronos2", "timesfm25", "moirai2")

# (A) 군집: 오라클 구간 폭(q9-q1) = 그날의 실제 조건부 변동성에 비례
orc = pd.read_parquet(SYN / "oracle_v4.parquet")
orc = orc[orc.scenario.str.startswith("CL")].assign(sig=lambda x: x.q9 - x.q1)[["scenario", "s", "day", "sig"]]
res = []
for f in sorted(glob.glob(str(ROWS / "*__synth.parquet"))):
    d = pd.read_parquet(f)
    d = d[d.scored & d.scenario.str.startswith("CL")].copy(); d["unit"] = d.unit.astype(int)
    if d.empty: continue
    d = d.merge(orc, left_on=["scenario", "unit", "day"], right_on=["scenario", "s", "day"], how="left")
    assert d.sig.notna().all()
    d["q"] = d.groupby("scenario").sig.transform(lambda s: pd.qcut(s, 5, labels=False) + 1)
    for v in ("raw", "cqrr_aci"):
        cov = ((d.y >= d[f"{v}_lo"]) & (d.y <= d[f"{v}_hi"]))
        g = pd.DataFrame({"scenario": d.scenario, "q": d.q, "cov": cov, "below": d.y < d[f"{v}_lo"], "above": d.y > d[f"{v}_hi"]})
        a = g.groupby(["scenario", "q"])[["cov", "below", "above"]].mean().mul(100).reset_index()
        a["model"], a["L"], a["input"], a["variant"] = d.model.iloc[0], d.L.iloc[0], d.input.iloc[0], v
        res.append(a)
A = pd.concat(res); A.to_csv(OUT / "E_cluster_vol_quintile.csv", index=False, encoding="utf-8-sig")
A["g"] = np.where(A.model.isin(TS), "TSFM", A.model)
w = A.pivot_table(index=["g", "variant", "scenario", "model", "L", "input"], columns="q", values="cov")
w["gap"] = w[1] - w[5]
print("[A] 군집: Q1(조용)·Q5(변동 큼) 포함률과 차이, 조건 평균(범위)")
s = w.reset_index().groupby(["g", "variant", "scenario"]).agg(q1=(1, "mean"), q5=(5, "mean"), gap=("gap", "mean"), gmin=("gap", "min"), gmax=("gap", "max")).round(1)
print(s.to_string())

# (B) 합성 상·하방
a = pd.read_csv(OUT / "A_synth.csv"); a = a[a.model.isin(TS) & a.variant.isin(["raw", "cqrr_aci"])]
a["axis"] = a.scenario.str.split("_").str[0]
print("\n[B] 합성 TSFM 상·하방 이탈률(%) 범위")
print(a.groupby(["variant", "axis"]).agg(below_min=("below_pct", "min"), below_max=("below_pct", "max"), above_min=("above_pct", "min"), above_max=("above_pct", "max")).round(1).to_string())
print(a[a.axis == "TL"].groupby(["variant", "scenario"]).agg(below=("below_pct", "mean"), above=("above_pct", "mean")).round(1).to_string())

# (C) 실제 주식 상·하방 검정: 달력 월별 비율의 t검정(목표 10%), 하방-상방 월별 차이의 t검정, Holm(16)
real = R.load(ROWS, "real"); real = real[real.scored & real.model.isin(TS)].copy()
real["month"] = pd.to_datetime(real.date).dt.to_period("M")
rows = []
for v in ("raw", "cqrr_aci"):
    for (m, L, k), g in real.groupby(["model", "L", "input"]):
        mm = g.groupby("month")[[f"{v}_below", f"{v}_above"]].mean()
        b, u = mm[f"{v}_below"], mm[f"{v}_above"]
        rows.append(dict(variant=v, model=m, L=L, input=k, below=g[f"{v}_below"].mean() * 100, above=g[f"{v}_above"].mean() * 100,
                         p_below=stats.ttest_1samp(b, .1).pvalue, p_above=stats.ttest_1samp(u, .1).pvalue, p_diff=stats.ttest_1samp(b - u, 0).pvalue))
Cc = pd.DataFrame(rows)
for v in ("raw", "cqrr_aci"):
    m = Cc.variant == v
    for c in ("p_below", "p_above", "p_diff"):
        Cc.loc[m, c + "_holm"] = R.holm(Cc.loc[m, c].values)
Cc.to_csv(OUT / "E_real_tails_test.csv", index=False, encoding="utf-8-sig")
print("\n[C] 실제 주식: 10%와 유의하게 다른 조건 수(Holm 5%), 하방≠상방 유의 조건 수")
for v in ("raw", "cqrr_aci"):
    x = Cc[Cc.variant == v]
    print(v, "하방≠10%:", int((x.p_below_holm < .05).sum()), "상방≠10%:", int((x.p_above_holm < .05).sum()), "하방≠상방:", int((x.p_diff_holm < .05).sum()), "/16",
          "| 하방 큰 쪽:", int(((x.p_diff_holm < .05) & (x.below > x.above)).sum()))
print(Cc[Cc.variant == "raw"][["model", "L", "input", "below", "above", "p_diff_holm"]].round(3).to_string())
