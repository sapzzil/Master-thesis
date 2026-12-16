# 군집(CL) 오라클에 ACI를 적용했을 때 국면별 치우침이 생기는 이유 점검 (313차)
# 1) 오라클이 구간을 벗어난 다음 날의 변동성 비율, 2) 다음 날 ACI 폭 배율, 3) 참 변동성 5분위 Q1-Q5(저변동-고변동) 차와 시계열 단위 부트스트랩 90% CI
# 사용: python -I rev_aci_mechanism.py <rows 폴더> <출력 csv>
import sys, pandas as pd, numpy as np
rows, out = sys.argv[1], sys.argv[2]
o = pd.read_parquet(f"{rows}/oracle__L0_-__synth.parquet"); o = o[o.scenario.str.startswith("CL")].sort_values(["scenario", "unit", "day"])
o["sig"] = o.raw_hi - o.raw_lo
o["miss"] = ((o.y < o.raw_lo) | (o.y > o.raw_hi)).astype(int)
o["ratio"] = o.groupby(["scenario", "unit"]).sig.shift(-1) / o.sig
o["mult_next"] = ((o.cqrr_aci_hi - o.cqrr_aci_lo) / o.sig).groupby([o.scenario, o.unit]).shift(-1)
res = []
s = o[o.scored.astype(bool)].copy()
s["q"] = s.groupby("scenario").sig.transform(lambda x: pd.qcut(x, 5, labels=False) + 1)
rng = np.random.default_rng(0)
for sc, g in o.groupby("scenario"):
    r = {"scenario": sc}
    for m in (0, 1):
        r[f"sig_ratio_after_miss{m}"] = g[g.miss == m].ratio.mean()
        r[f"aci_mult_after_miss{m}"] = g[g.miss == m].mult_next.mean()
    gs = s[s.scenario == sc]
    for v in ("raw", "cqrr_aci"):
        gs = gs.assign(c=((gs.y >= gs[v + "_lo"]) & (gs.y <= gs[v + "_hi"])).astype(float))
        gu = {u: d for u, d in gs.groupby("unit")}; units = list(gu)
        pt = gs[gs.q == 1].c.mean() - gs[gs.q == 5].c.mean()
        bs = []
        for _ in range(500):
            d = pd.concat([gu[u] for u in rng.choice(units, len(units))]); bs.append(d[d.q == 1].c.mean() - d[d.q == 5].c.mean())
        r[f"{v}_gap_q1_q5_pp"], r[f"{v}_ci5"], r[f"{v}_ci95"] = pt * 100, np.percentile(bs, 5) * 100, np.percentile(bs, 95) * 100
        for q in range(1, 6):
            r[f"{v}_cov_q{q}"] = gs[gs.q == q].c.mean() * 100
    res.append(r)
pd.DataFrame(res).round(3).to_csv(out, index=False, encoding="utf-8-sig")
