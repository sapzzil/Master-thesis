# ACI 보폭(γ)에 따른 국면별 치우침 점검 (313차): 오라클(군집·국면 전환)과 TSFM 한 조건
# 사용: python -I rev_gamma_regime.py <rows 폴더> <국면 상태 parquet> <출력 csv>
import sys, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rev_calibrate as RC
rows, states_p, out = sys.argv[1], sys.argv[2], sys.argv[3]
states = pd.read_parquet(states_p)
GAMMAS = [0.005, 0.01, 0.02, 0.05, 0.1]
files = {"oracle": "oracle__L0_-__synth.parquet", "chronos2_252_return": "chronos2__L252_return__synth.parquet"}
res = []
for name, f in files.items():
    d = pd.read_parquet(f"{rows}/{f}")
    d = d[d.scenario.str.match(r"(CL|RS|RF)_L[2-5]")].sort_values(["scenario", "unit", "day"])
    d["unit"] = d["unit"].astype(str)
    for g in GAMMAS:
        RC.G = g
        parts = []
        for (sc, u), x in d.groupby(["scenario", "unit"], sort=False):
            cl, ch = RC.calib(x.raw_lo.to_numpy(), x.raw_hi.to_numpy(), x.y.to_numpy(), True, "aci")
            parts.append(x.assign(cl=cl, ch=ch))
        z = pd.concat(parts); z = z[z.scored.astype(bool)]
        z["c"] = ((z.y >= z.cl) & (z.y <= z.ch)).astype(float)
        z["sig"] = z.raw_hi - z.raw_lo
        for sc, x in z.groupby("scenario"):
            r = {"forecaster": name, "gamma": g, "scenario": sc, "cov": x.c.mean() * 100}
            if sc.startswith("CL"):
                q = pd.qcut(x.sig, 5, labels=False) + 1
                r["low_cov"], r["high_cov"] = x.c[q == 1].mean() * 100, x.c[q == 5].mean() * 100
            else:
                s = x.merge(states.assign(unit=states.unit.astype(str)), on=["scenario", "unit", "day"], how="left")
                r["low_cov"], r["high_cov"] = s.c[s.state == 0].mean() * 100, s.c[s.state == 1].mean() * 100
            r["gap_low_minus_high"] = r["low_cov"] - r["high_cov"]
            res.append(r)
pd.DataFrame(res).round(2).to_csv(out, index=False, encoding="utf-8-sig")
