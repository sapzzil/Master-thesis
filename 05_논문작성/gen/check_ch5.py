# 5장 본문 숫자를 결과 파일에서 다시 계산해 원고와 대조한다(일반 반올림). 표는 gen/ch5_tables.py로 만든 값과 대조.
# 오라클 모형의 직전 20일·같은 기간 변동성 값은 예측 원본(oracle_v4.parquet, synthetic_v4.parquet)이 있을 때만 계산: 인자로 그 폴더를 준다.
import sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import ch5_tables as C
import pandas as pd, numpy as np
from scipy import stats
RH, sg, TS, T, V = C.RH, C.sg, C.TS, C.T, C.V
MD = (C.ROOT/"05_논문작성/원고_v5/06_제5장_요인분석.md").read_text(encoding="utf-8")
ok = True
def check(name, text):
    global ok; hit = text in MD; ok &= hit; print(("OK  " if hit else "MISS"), name, "->", text)
md = lambda rows: "\n".join("| " + " | ".join(r) + " |" for r in rows)
check("표 5-1", md(C.t51())); check("표 5-2", md(C.t52())); check("표 5-4", md(C.t54()))
A = C.t53_55()
for r in A["55"]: check("표 5-5 행", " | ".join(r) + " |")
check("표 5-3(분해)", md(C.t53_decomp()))
t2 = pd.read_csv(T/"T2_H1_H3_levels.csv"); t2 = t2[(t2.comparison == "L5-L1") & t2.model.isin(TS)]
c = t2[t2.axis == "CL"]; check("H2-1 지지 수", "두 조건에서만"); print("    CL 판정", c.판정.value_counts().to_dict())
pass  # 352차: 지지 조건 값은 본문에서 뺌(표 5-1)
tl = t2[t2.axis == "TL"]; check("꼬리 반대 수", f"16개 조건 가운데 {(tl.판정 == '반대 방향 유의').sum()}개"); print("    TSFM 꼬리 범위(본문에서 뺌)", sg(tl.dcov.min()*100), sg(tl.dcov.max()*100))
nu = pd.read_json(C.ROOT/"04_실험코드/data/raw_v4/synthetic_levels_v4.json", typ="series")["tail_nu"]["L5"]
z = stats.norm.ppf(0.9); check("t분포 계산", f"{sg((2*stats.t.cdf(z*np.sqrt(nu/(nu-2)), nu)-1-0.8)*100)}%p이고")
rf = t2[t2.axis == "RF"]; check("전환 빈도 반대 수", f"{(rf.판정 == '반대 방향 유의').sum()}개 조건에서"); print("    전환 빈도 최대", RH(rf.dcov.max()*100), "전환 크기 판정", t2[t2.axis == "RS"].판정.unique())
s = pd.read_csv(T/"T1_synth_scenarios.csv"); s["e"] = (s["cov"]-0.8)*100
r = pd.read_csv(T/"T6_real_coverage_H5.csv"); r = r[r.panel == "ALL"].copy(); r["e"] = (r["cov"]-0.8)*100
j = pd.concat([s[s.scenario == "L1"].set_index(["model", "L", "input"]).e, r.set_index(["model", "L", "input"]).e], axis=1, keys=["a", "b"]).dropna(); j["d"] = (j.a-j.b).abs()
check("L1-실제 평균", f"평균 {RH(j.d.mean()):.1f}%p였고"); check("상관", f"{j.a.corr(j.b):.2f}이었고"); jj = j.drop(("timesfm25", 252, "price")); check("상관(제외)", f"{jj.a.corr(jj.b):.2f}였다")
d = pd.read_csv(V/"D_synth_true_regime.csv"); d = d[d.variant == "raw"]; t = d[d.model.isin(TS)]
L3 = ["RF_L3", "RF_L4", "RF_L5", "RS_L3", "RS_L5"]; m = t[t.scenario.isin(L3)].groupby("scenario").gap_calm_turb.mean()
check("L3 이상 평균 범위", f"평균 {RH(m.min()):.1f}~{RH(m.max()):.1f}%p"); sh = d.n_turb/(d.n_calm+d.n_turb)*100
check("고변동 비중", f"{RH(sh.min()):.0f}~{RH(sh.max()):.0f}%(데이터를"); cm = t[t.scenario.isin(L3)].groupby("scenario").cov_calm.mean(); print("    저변동 들어간 비율 최솟값(80% 이상인지)", cm.min()); assert cm.min() >= 80
dd = [float(x[4]) for x in C.t54()]; check("TSFM−오라클 범위", f"{min(v for v, n in zip(dd, C.t54()) if n[0] in ('전환 빈도 L3', 'L4', '전환 크기 L3', '전환 크기 L5'))}~{max(dd)}%p")
check("RF_L5 차이", f"차이가 {dd[3]}%p")
e = pd.read_csv(V/"E_cluster_vol_quintile.csv"); e = e[e.variant == "raw"]; p = e.pivot_table(index=["model", "L", "input", "scenario"], columns="q", values="cov").reset_index(); p["g"] = p[1]-p[5]
x = p[p.model.isin(TS)]; check("군집 TSFM", f"{sg(x.g.min())}%p에서 {sg(x.g.max())}%p까지"); o = p[p.model == "oracle"].g
check("군집 오라클", f"{sg(o.iloc[(o.abs()).argmin()])}~{sg(o.iloc[(o.abs()).argmax()])}%p"); m = x.groupby("scenario").g.mean(); check("군집 TSFM 평균", f"평균 {sg(m.max())}~{sg(m.min())}%p였지만"); import math; print("    군집 오라클 표준오차(1,200일)", round(math.sqrt(2*.16/1200)*100, 2)); assert len(e[(e.model == "oracle") & (e.q == 1)]) == 4
h = pd.read_csv(V/"H_exante_regime.csv"); h = h[(h.v == "raw") & (h.scen == "L1")]; h = h[h.cond.str.split("__").str[0].isin(TS)]
check("직전 20일 TSFM", f"평균 {sg(h.gap.mean())}%p의 차이")
if len(sys.argv) > 1:
    P = Path(sys.argv[1]); sy = pd.read_parquet(P/"synthetic_v4.parquet"); orc = pd.read_parquet(P/"oracle_v4.parquet")
    sy = sy[sy.t >= 452].copy(); sy["day"] = sy.t-451; q = orc.merge(sy[["scenario", "s", "day", "r"]], on=["scenario", "s", "day"]).sort_values(["scenario", "s", "day"])
    q["c"] = ((q.r >= q.q1) & (q.r <= q.q9)).astype(float); q["pv"] = q.groupby(["scenario", "s"]).r.transform(lambda v: v.shift(1).rolling(20).std())
    a = q[q.day > 20].copy(); a["k"] = a.groupby("scenario").pv.transform(lambda v: pd.qcut(v, 5, labels=False)+1)
    g = a.groupby(["scenario", "k"]).c.mean().unstack()*100; g = g[1]-g[5]
    print("    오라클 직전 20일 L1(본문: 치우침 없음)", sg(g['L1'])); print("    오라클 직전 20일 범위(본문에서 뺌)", sg(g.min()), sg(g.max()))
    l = a[a.scenario == "L1"].copy(); l["b"] = (l.day-21)//20; l["rv"] = l.groupby(["s", "b"]).r.transform("std"); l["k"] = pd.qcut(l.rv, 5, labels=False)+1
    gg = l.groupby("k").c.mean()*100; check("오라클 같은 기간 L1", f"{RH(gg[1]-gg[5]):.1f}%p로")
else:
    print("(오라클 원본 폴더를 주지 않아 직전 20일·같은 기간 값은 건너뜀)")
print("전체 일치" if ok else "불일치 있음"); sys.exit(0 if ok else 1)
