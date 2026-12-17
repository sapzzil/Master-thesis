# 6장 본문 숫자를 결과 파일에서 다시 계산해 원고와 대조한다(일반 반올림). 사용: python3 gen/check_ch6.py <오라클 원본 폴더>
import sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import ch6_tables as C
import pandas as pd
RH, sg, TS, V, R2 = C.RH, C.sg, C.TS, C.V, C.R2
MD = (C.ROOT/"05_논문작성/원고_v5/07_제6장_사후보정.md").read_text(encoding="utf-8")
ok = True
def check(name, text):
    global ok; hit = text in MD; ok &= hit; print(("OK  " if hit else "MISS"), name, "->", text.split("\n")[0][:70])
md = lambda rows: "\n".join("| " + " | ".join(r) + " |" for r in rows)
t61 = C.t61(); check("표 6-1", md([["보정하지 않음", "-"] + t61[0][3:]] + [r[1:] for r in t61[1:]]))
check("표 6-2", md(C.t62())); check("표 6-3", md(C.t63())); check("표 6-5", md(C.t65()))
if len(sys.argv) > 1: check("표 6-4", md(C.t64(sys.argv[1])))
s = pd.read_csv(V/"A_synth.csv"); r = pd.read_csv(V/"A_real.csv")
a = s[s.variant == "cqrr_aci"]; b = r[r.variant == "cqrr_aci"]
print("    보정 후 전부 허용 범위 안:", a.within.all(), b.within.all())
check("6.1 합성", f"합성 데이터에서 {sg(a.err_pp.min())}~{sg(a.err_pp.max())}%p"); check("6.1 실제", f"실제 주식에서 {sg(b.err_pp.min())}~{sg(b.err_pp.max())}%p")
st = s[s.model.isin(TS)]; x = st[st.variant.isin(["cqr_split", "cqrr_split"])]; w = (x.hi90_pp-x.lo90_pp).groupby(x.variant).mean(); m = x.groupby("variant").err_pp.mean()
check("고정 CI 폭", f"평균 {RH(w.min()):.1f}~{RH(w.max()):.1f}%p"); check("고정 평균 오차", f"평균 {RH(m.min()):.1f}~{RH(m.max()):.1f}%p 더 들어갔고"); assert m.min() > 0
o = s[(s.model == "oracle") & (s.variant == "cqrr_split")]; check("오라클 고정", "허용 범위 안에 든 경우가 없었다"); assert int(o.within.sum()) == 0; print("    오라클 고정 허용 범위 안:", int(o.within.sum()))
c = st[st.variant == "cqrr_aci"]; R3 = lambda v: f"{__import__('decimal').Decimal(str(round(v, 10))).quantize(__import__('decimal').Decimal('0.001'), __import__('decimal').ROUND_HALF_UP)}"
print("    IS 합성 범위·개수(본문에서 뺌):", R3(c.is_ratio.min()), R3(c.is_ratio.max()), (c.is_ratio > 1).sum())
lo = c[c.is_ratio < 1]; print("    1보다 작은 경우:", lo.groupby(["model", "L", "input"]).size().to_dict())
d = r[(r.variant == "cqrr_aci") & r.model.isin(TS)]; up = d[d.is_ratio > 1].is_ratio; check("IS 실제", f"16개 조건 가운데 {len(up)}개에서 보정 전보다 {RH((up.min()-1)*100):.1f}~{RH((up.max()-1)*100):.1f}% 커졌고"); print("    오라클 IS 모두 1 초과:", (s[(s.model == "oracle") & (s.variant == "cqrr_aci")].is_ratio > 1).all())
w = st[st.variant == "cqrr_aci"]
dd = pd.read_csv(V/"D_synth_true_regime.csv"); q = dd[(dd.variant == "cqrr_aci") & dd.model.isin(TS)]
ht = q[q.scenario.isin(["RS_L3", "RS_L5", "RF_L4", "RF_L5"])].cov_turb; check("고변동 포함", f"{RH(ht.min()):.1f}~{RH(ht.max()):.1f}%에 그쳤다")
t63 = {r[0]: r for r in C.t63()}; cl = [t63[f"군집 L{i}"] for i in range(2, 6)]
f = lambda v: float(v.replace("−", "-"))
print("    군집 TSFM 보정 후(본문에서 뺌, 표 6-3)", f"평균 {sg(max(f(r[2]) for r in cl))}~{sg(min(f(r[2]) for r in cl))}%p")
check("군집 오라클 보정 전", f"표본 변동으로 {sg(max(f(r[4]) for r in cl))}~{sg(min(f(r[4]) for r in cl))}%p였지만"); check("군집 오라클 보정 후", f"보정 후에는 {sg(max(f(r[5]) for r in cl))}~{sg(min(f(r[5]) for r in cl))}%p로")
inc = [round(f(r[4])-f(r[5]), 1) for r in cl]; print("    증가폭(본문에서 뺌)", min(inc), max(inc))
mc = pd.read_csv(V/"H_aci_mechanism_CL.csv"); print("    σ 배율(본문에서 뺌, 커졌다만)", R2(mc.sig_ratio_after_miss1.min()), R2(mc.sig_ratio_after_miss0.max())); assert mc.sig_ratio_after_miss1.min() > mc.sig_ratio_after_miss0.max()
check("폭 배율 다음 날", f"벗어난 다음 날 {R2(mc.aci_mult_after_miss1.mean())}배, 그 밖의 날 {R2(mc.aci_mult_after_miss0.mean())}배")
g = pd.read_csv(V/"H_gamma_regime.csv"); go = g[g.forecaster == "oracle"].pivot(index="gamma", columns="scenario", values="gap_low_minus_high")
z = go.loc[0.0, ["CL_L3", "CL_L4", "CL_L5"]]; check("γ=0 L3 이상", f"L3 이상에서 {sg(z.max())}~{sg(z.min())}%p")
print('    γ L2·L5(7.3에서 사용):', sg(go.loc[0.0, 'CL_L2']), sg(go.loc[0.1, 'CL_L2']), sg(go.CL_L5.max()), sg(go.CL_L5.min()))
print("    L2~L4 γ>0이 γ=0보다 큼:", all((go.loc[gm, c] < go.loc[0.0, c]) for gm in [0.01, 0.02, 0.05, 0.1] for c in ["CL_L2", "CL_L3", "CL_L4"]))
gt = g[g.forecaster != "oracle"].pivot(index="gamma", columns="scenario", values="gap_low_minus_high"); check("Chronos-2 RS_L5", f"{RH(gt.loc[0.0, 'RS_L5']):.1f}%p → {RH(gt.loc[0.1, 'RS_L5']):.1f}%p")
t = pd.read_csv(V/"E_real_tails_test.csv")
for v, nm in [("raw", "보정 전"), ("cqrr_aci", "보정 후")]:
    x = t[(t.variant == v) & t.model.isin(TS)]
    check("하한·상한 보정 후", f"각각 {RH(min(x.below.min(), x.above.min())):.1f}~{RH(max(x.below.max(), x.above.max())):.1f}%로") if v == "cqrr_aci" else None; print(f"    유의 {nm}:", int((x.p_diff_holm < 0.05).sum()), x[(x.p_diff_holm < 0.05)][["below", "above"]].round(1).values.tolist())
c5 = pd.read_csv(V/"C_real_vs_baselines.csv"); c5 = c5[(c5.variant == "cqrr_aci") & (c5.ref == "rw")]; check("RW 대비", f"{RH(-c5.impr_pct.max()):.1f}~{RH(-c5.impr_pct.min()):.1f}% 컸다")
print("전체 일치" if ok else "불일치 있음"); sys.exit(0 if ok else 1)
