# 6장 표 6-1~6-5 숫자를 결과 파일에서 만든다(일반 반올림). 표 6-4는 오라클 원본이 있어야 함(인자로 폴더).
import sys, importlib.util, warnings; warnings.filterwarnings("ignore")
import pandas as pd, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import ch5_tables as C5
RH, sg, TS, NM, ORDER, cond, ROOT = C5.RH, C5.sg, C5.TS, C5.NM, C5.ORDER, C5.cond, C5.ROOT
from decimal import Decimal, ROUND_HALF_UP
R2 = lambda v: f"{Decimal(str(round(v, 10))).quantize(Decimal('0.01'), ROUND_HALF_UP)}"
V = ROOT/"04_실험코드/results_v4_rev"
def t61():
    s = pd.read_csv(V/"A_synth.csv"); r = pd.read_csv(V/"A_real.csv"); s = s[s.model.isin(TS)]; r = r[r.model.isin(TS)]
    n = lambda d, v: str(int(d[d.variant == v].within.sum()))
    rows = [["보정 전", "-", "-"] + [n(s, "raw"), n(s, "raw"), n(r, "raw"), n(r, "raw")]]
    for lab, rec, rate, a, b in [("고정", "처음 20일", "80%로 고정", "cqr_split", "cqrr_split"), ("기록만 갱신", "날마다 더함", "80%로 고정", "cqr_online", "cqrr_online"), ("본 연구의 보정", "날마다 더함", "날마다 고침", "cqr_aci", "cqrr_aci")]:
        rows.append([lab, rec, rate, n(s, a), n(s, b), n(r, a), n(r, b)])
    return rows
def t62():
    s = pd.read_csv(V/"A_synth.csv"); s = s[s.variant == "cqrr_aci"]; out = []
    for k in [k for k in ORDER if k[0] != "garch_t"] + [("oracle", 0, "-")]:
        x = s[(s.model == k[0]) & (s.L == k[1]) & (s.input == k[2])]
        c = ("오라클 모형", "-") if k[0] == "oracle" else cond(*k)
        out.append(list(c) + [f"{R2(x.width_ratio.min())}~{R2(x.width_ratio.max())}", f"{R2(x.width_vs_oracle.min())}~{R2(x.width_vs_oracle.max())}"])
    return out
SC = [("RF_L2", "전환 빈도 L2"), ("RF_L3", "전환 빈도 L3"), ("RF_L4", "L4"), ("RF_L5", "전환 빈도 L5"), ("RS_L2", "전환 크기 L2"), ("RS_L3", "전환 크기 L3"), ("RS_L5", "전환 크기 L5")]
CLS = [("CL_L2", "군집 L2"), ("CL_L3", "군집 L3"), ("CL_L4", "군집 L4"), ("CL_L5", "군집 L5")]
def regime_vals():
    d = pd.read_csv(V/"D_synth_true_regime.csv"); e = pd.read_csv(V/"E_cluster_vol_quintile.csv")
    p = e.pivot_table(index=["model", "L", "input", "scenario", "variant"], columns="q", values="cov").reset_index(); p["gap_calm_turb"] = p[1]-p[5]
    return pd.concat([d[["model", "L", "input", "scenario", "variant", "gap_calm_turb"]], p[["model", "L", "input", "scenario", "variant", "gap_calm_turb"]]])
def t63():
    a = regime_vals(); out = []
    for sc, nm in SC + CLS:
        g = lambda v, m: a[(a.scenario == sc) & (a.variant == v) & (a.model.isin(TS) if m == "t" else a.model == "oracle")].gap_calm_turb
        po = g("cqrr_aci", "t")
        out.append([nm, sg(g("raw", "t").mean()), sg(po.mean()), f"{sg(po.min())}~{sg(po.max())}", sg(g("raw", "o").iloc[0]), sg(g("cqrr_aci", "o").iloc[0])])
    return out
def t64(folder):
    spec = importlib.util.spec_from_file_location("rc", ROOT/"04_실험코드/src_v4_rev/rev_calibrate.py"); rc = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(ROOT/"04_실험코드/src_v4")); spec.loader.exec_module(rc)
    P = Path(folder); s = pd.read_parquet(P/"synthetic_v4.parquet"); o = pd.read_parquet(P/"oracle_v4.parquet")
    s = s[s.t >= 452].copy(); s["day"] = s.t-451
    d = o[o.scenario.str.startswith("CL")].merge(s[["scenario", "s", "day", "r"]], on=["scenario", "s", "day"]).sort_values(["scenario", "s", "day"]).reset_index(drop=True)
    cl, ch = np.empty(len(d)), np.empty(len(d))
    for _, g in d.groupby(["scenario", "s"]):
        a, b = rc.calib(g.q1.values, g.q9.values, g.r.values, True, "aci"); cl[g.index], ch[g.index] = a, b
    d["cl"], d["ch"], d["sig"] = cl, ch, d.q9-d.q1
    d["m0"] = ((d.r < d.q1) | (d.r > d.q9)).astype(int); d["m1"] = ((d.r < d.cl) | (d.r > d.ch)).astype(int)
    for m in ["m0", "m1"]: d[m+"p"] = d.groupby(["scenario", "s"])[m].transform(lambda x: x.shift(1).rolling(5, min_periods=5).sum())
    x = d[d.day > 20].copy(); x["q"] = x.groupby("scenario").sig.transform(lambda v: pd.qcut(v, 5, labels=False)+1)
    x["c"] = ((x.r >= x.cl) & (x.r <= x.ch)).astype(float); x["mult"] = (x.ch-x.cl)/x.sig
    t = x.groupby(["scenario", "q"]).agg(c=("c", "mean"), m0=("m0p", "mean"), m1=("m1p", "mean"), mult=("mult", "mean")).groupby("q").mean()
    return [[str(q), R2(r.m0), R2(r.m1), R2(r.mult), f"{RH(r.c*100):.1f}"] for q, r in t.iterrows()]
def t65():
    c = pd.read_csv(V/"C_real_vs_baselines.csv"); c = c[c.variant == "cqrr_aci"]; out = []
    lab = {"기준이 나음": None, "차이 없음": "차이 없음", "TSFM이 나음": "TSFM이 나음"}
    for k in [k for k in ORDER if k[0] in TS]:
        row = list(cond(*k))
        for ref, nm in [("rw", "RW가 나음"), ("garch_t", "GARCH-t가 나음")]:
            x = c[(c.ref == ref) & (c.model == k[0]) & (c.L == k[1]) & (c.input == k[2])]
            row += ["-", "-"] if x.empty else [sg(x.impr_pct.iloc[0]), lab[x.verdict.iloc[0]] or nm]
        out.append(row)
    return out
if __name__ == "__main__":
    md = lambda rows: "\n".join("| " + " | ".join(r) + " |" for r in rows)
    for f in (t61, t62, t63, t65): print(md(f()), "\n")
    if len(sys.argv) > 1: print(md(t64(sys.argv[1])))
