"""Jheng 외 방식 재현: 보정한 TSFM vs 보정하지 않은 기준 모형(RW, GARCH-t)의 interval score 비교"""
import sys, pathlib, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rev_analysis as R
rows = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
real = R.load(rows, "real"); rs = real[real["scored"]].copy()
rs["month"] = pd.to_datetime(rs["date"]).dt.to_period("M").astype(str)
key = ["unit", "date"]; res = []
for tv, rv in [("cqrr_aci", "raw"), ("cqrr_aci", "cqrr_aci"), ("raw", "raw")]:
    for ref, conds in [("rw", [(L, k) for L in (21, 252) for k in ("return", "price")]), ("garch_t", [(252, k) for k in ("return", "price")])]:
        sub = []
        for m in ("chronos_t5_base", "chronos2", "timesfm25", "moirai2"):
            for L, k in conds:
                a = rs[(rs.model == m) & (rs.L == L) & (rs.input == k)].set_index(key)
                b = rs[(rs.model == ref) & (rs.L == (L if ref == "rw" else 252))].set_index(key)
                j = a[[f"{tv}_is", "month"]].join(b[[f"{rv}_is", f"{rv}_cov"]].add_suffix("_ref"), how="inner").dropna()
                D = (j[f"{tv}_is"] - j[f"{rv}_is_ref"]).groupby(j["month"]).mean()
                sub.append(dict(tsfm=tv, ref_variant=rv, ref=ref, model=m, L=L, input=k, ref_cov=j[f"{rv}_cov_ref"].mean() * 100,
                                impr_pct=(1 - j[f"{tv}_is"].sum() / j[f"{rv}_is_ref"].sum()) * 100, p=float(stats.ttest_1samp(D, 0).pvalue)))
        sub = pd.DataFrame(sub); sub["p_holm"] = R.holm(sub.p.values); res.append(sub)
r = pd.concat(res); r["verdict"] = np.where(r.p_holm >= .05, "차이없음", np.where(r.impr_pct > 0, "TSFM우세", "기준우세"))
r.to_csv(out / "C2_mixed_compare.csv", index=False, encoding="utf-8-sig")
print(r.groupby(["tsfm", "ref_variant", "ref", "verdict"]).size().unstack(fill_value=0))
print(r.groupby(["tsfm", "ref_variant", "ref"]).agg(ref_cov=("ref_cov", "mean"), impr_min=("impr_pct", "min"), impr_max=("impr_pct", "max")).round(2))
print(r[(r.tsfm=="cqrr_aci")&(r.ref_variant=="raw")].groupby(["ref","L"]).ref_cov.mean().round(2))
