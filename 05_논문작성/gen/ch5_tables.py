# 5장 표 5-1, 5-2, 5-4, 5-5의 숫자를 결과 파일에서 만든다(일반 반올림). 사용: python3 gen/ch5_tables.py
import pandas as pd, numpy as np
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; T = ROOT/"04_실험코드/results_v4_t5fix/tables"; V = ROOT/"04_실험코드/results_v4_rev"
RH = lambda v: float(Decimal(str(round(v, 10))).quantize(Decimal("0.1"), ROUND_HALF_UP))
sg = lambda v: ("+" if RH(v) > 0 else "") + f"{RH(v):.1f}".replace("-", "−") if RH(v) != 0 else "0.0"
TS = ["chronos_t5_base", "chronos2", "timesfm25", "moirai2"]
NM = {"chronos_t5_base": "Chronos-T5", "chronos2": "Chronos-2", "timesfm25": "TimesFM", "moirai2": "Moirai", "rw": "RW", "garch_t": "GARCH-t"}
ORDER = [(m, L, i) for m in TS for L, i in [(21, "return"), (21, "price"), (252, "return"), (252, "price")]] + [("rw", 21, "return"), ("rw", 252, "return"), ("garch_t", 252, "return")]
cond = lambda m, L, i: (NM[m], f"{L}일" if m in ("rw", "garch_t") else f"{'수익률' if i == 'return' else '가격'} {L}일")
def t51():
    t = pd.read_csv(T/"T2_H1_H3_levels.csv"); t = t[t.comparison == "L5-L1"]
    out = []
    for k in ORDER:
        row = list(cond(*k))
        for ax in ["CL", "TL", "RF", "RS"]:
            r = t[(t.model == k[0]) & (t.L == k[1]) & (t.input == k[2]) & (t.axis == ax)].iloc[0]; v = sg(r.dcov*100)
            v = f"**{v}**" if r.판정 == "지지" else v + ("*" if r.판정 == "반대 방향 유의" else "†" if r.판정 == "유의하나 작음" else "")
            row.append(v)
        out.append(row)
    return out
def t52():
    t = pd.read_csv(T/"T3_H4_friedman.csv"); lab = {"축마다 다름": "지지", "미지지": "지지되지 않음", "유의하나 작음": "유의하나 작음"}
    out = []
    for k in ORDER:
        r = t[(t.model == k[0]) & (t.L == k[1]) & (t.input == k[2])].iloc[0]
        out.append(list(cond(*k)) + [sg(-r[f"deficit_{a}"]*100) for a in ["CL", "TL", "RF", "RS"]] + [f"{RH(r.range*100):.1f}", lab.get(r.판정, "-")])
    return out
def t54():
    d = pd.read_csv(V/"D_synth_true_regime.csv"); d = d[d.variant == "raw"]; out = []
    for sc, nm in [("RF_L2", "전환 빈도 L2"), ("RF_L3", "전환 빈도 L3"), ("RF_L4", "L4"), ("RF_L5", "전환 빈도 L5"), ("RS_L2", "전환 크기 L2"), ("RS_L3", "전환 크기 L3"), ("RS_L5", "전환 크기 L5")]:
        x = d[(d.scenario == sc) & d.model.isin(TS)].gap_calm_turb; o = d[(d.scenario == sc) & (d.model == "oracle")].gap_calm_turb.iloc[0]
        out.append([nm, f"{RH(x.mean()):.1f}", f"{sg(x.min())}~{sg(x.max())}", f"{RH(o):.1f}", f"{RH(RH(x.mean())-RH(o)):.1f}"])
    return out
def anova(M):
    g = M.values.mean(); a = M.shape[1]*((M.mean(1)-g)**2).sum(); b = M.shape[0]*((M.mean(0)-g)**2).sum(); s = ((M-g)**2).values.sum()
    return [f"{RH(a/s*100):.1f}", f"{RH(b/s*100):.1f}", f"{RH((s-a-b)/s*100):.1f}"]
def t53_55():
    s = pd.read_csv(T/"T1_synth_scenarios.csv"); s = s[s.model.isin(TS)].copy(); s["e"] = (s["cov"]-0.8)*100; s["k"] = s.model+s.L.astype(str)+s.input
    M = s.pivot(index="k", columns="scenario", values="e")
    b = pd.read_csv(T/"T6c_real_coverage_by_stock.csv"); b = b[b.model.isin(TS)].copy(); b.index = b.model+b.L.astype(str)+b.input; X = (b.iloc[:, 3:]-0.8)*100
    d = pd.read_csv(V/"D_synth_true_regime.csv"); d = d[(d.variant == "raw") & d.model.isin(TS)].copy(); d["k"] = d.model+d.L.astype(str)+d.input
    e = pd.read_csv(V/"E_cluster_vol_quintile.csv"); e = e[(e.variant == "raw") & e.model.isin(TS)]
    p = e.pivot_table(index=["model", "L", "input", "scenario"], columns="q", values="cov").reset_index(); p["g"] = p[1]-p[5]; p["k"] = p.model+p.L.astype(str)+p.input
    x = "timesfm25252price"
    return {"53": [anova(M), anova(M.drop(x)), anova(X), anova(X.drop(x))],
            "55": [anova(M), anova(d.pivot(index="k", columns="scenario", values="gap_calm_turb")), anova(p.pivot(index="k", columns="scenario", values="g"))]}

def decomp(df, unit):
    """실험 조건 몫을 모델·입력 길이·입력 형태·조합으로 나눔(4×2×2 균형). df 열: model,L,input,unit,e"""
    g = df.e.mean(); tot = ((df.e - g) ** 2).sum(); out = []
    for f in ["model", "L", "input"]:
        out.append(((df.groupby(f).e.transform("mean") - g) ** 2).sum())
    cond = ((df.groupby(["model", "L", "input"]).e.transform("mean") - g) ** 2).sum()
    un = ((df.groupby(unit).e.transform("mean") - g) ** 2).sum()
    vals = out + [cond - sum(out), cond, un, tot - cond - un]
    return [f"{RH(v / tot * 100):.1f}" for v in vals]
def t53_decomp():
    s = pd.read_csv(T/"T1_synth_scenarios.csv"); s = s[s.model.isin(TS)].copy(); s["e"] = (s["cov"]-0.8)*100
    b = pd.read_csv(T/"T6c_real_coverage_by_stock.csv"); b = b[b.model.isin(TS)]
    r = b.melt(id_vars=["model", "L", "input"], var_name="stock", value_name="cov"); r["e"] = (r["cov"]-0.8)*100
    x = lambda d: d[~((d.model == "timesfm25") & (d.L == 252) & (d.input == "price"))]
    return [["합성 데이터"] + decomp(s, "scenario"), ["합성 데이터(TimesFM 가격 252일 제외)"] + decomp(x(s), "scenario"),
            ["실제 주식"] + decomp(r, "stock"), ["실제 주식(TimesFM 가격 252일 제외)"] + decomp(x(r), "stock")]
if __name__ == "__main__":
    md = lambda rows: "\n".join("| " + " | ".join(r) + " |" for r in rows)
    print(md(t51())); print(); print(md(t52())); print(); print(md(t54())); print(); print(t53_55())
