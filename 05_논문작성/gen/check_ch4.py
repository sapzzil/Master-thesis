# 4장 본문 숫자를 결과 파일에서 다시 계산해 원고와 대조한다 (333차~).
import re, sys
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "04_실험코드/results_v4_t5fix/tables"
MD = (ROOT / "05_논문작성/원고_v5/05_제4장_캘리브레이션_평가.md").read_text(encoding="utf-8")
TSFM = ["chronos_t5_base", "chronos2", "timesfm25", "moirai2"]
ok = True

def check(name, text):
    global ok
    hit = text in MD
    ok &= hit
    print(("OK  " if hit else "MISS"), name, "->", text)

from decimal import Decimal, ROUND_HALF_UP
RH = lambda v: float(Decimal(str(round(v, 10))).quantize(Decimal("0.1"), ROUND_HALF_UP))
f = lambda x: f"{RH(x):+.1f}".replace("-", "−")
s = pd.read_csv(T / "T1_synth_scenarios.csv"); s["e"] = (s["cov"] - 0.8) * 100
o = s[s.model == "oracle"]
check("오라클 범위", f"{f(o.e.min())}~{f(o.e.max())}%p")
l1 = s[(s.scenario == "L1") & s.model.isin(TSFM)]
check("L1 초과 수", f"16개 실험 조건 가운데 {(l1.e.abs() > 2).sum()}개")
check("L1 최소", f"{f(l1.e.min()).lstrip('+')}%p")
check("L1 최대", f"{f(l1.e.max())}%p")
tf = l1[(l1.model == "timesfm25") & (l1.L == 252)].set_index("input").e
check("TimesFM 252 수익률", f"{f(tf['return'])}%p")
neg21 = l1[(l1.L == 21) & (l1.model != "chronos2")]
print("    21일 Chronos-2 제외 모두 음수:", (neg21.e < 0).all())
r = pd.read_csv(T / "T6_real_coverage_H5.csv"); r = r[(r.panel == "ALL") & r.model.isin(TSFM)].copy()
r["e"] = (r["cov"] - 0.8) * 100
check("실제 초과 수", f"16개 실험 조건 가운데 {(r.e.abs() > 2).sum()}개")
pass  # 351차: 본문에서 뺌(그림 4-2)
# check("실제 최소", f"{f(r.e.min()).lstrip('+')}%p")
# check("실제 최대", f"{f(r.e.max())}%p")
tr = r[(r.model == "timesfm25") & (r.L == 252) & (r.input == "return")].e.iloc[0]
check("실제 TimesFM 252 수익률", f"로그수익률 입력에서도 {f(tr)}%p")
b = pd.read_csv(T / "T6c_real_coverage_by_stock.csv"); b = b[b.model.isin(TSFM)]
x = (b.iloc[:, 3:] - 0.8) * 100; rg = x.max(axis=1) - x.min(axis=1)
# check("종목 사이 범위", f"{RH(rg.min()):.1f}~{RH(rg.max()):.1f}%p")
h = pd.read_csv(T / "T7_H6_real.csv"); h["i"] = h.impr_vs_rw * 100
for _, row in h.iterrows():
    check(f"표 4-1 {row.model} {row.input} {row.L}", f"| {f(row.i)} |".replace("+0.0", "0.0") if abs(row.i) >= 0.05 else "")
check("RW 우위 수", f"{(h.판정.str.contains('RW')).sum()}개에서")
worse = h[~((h.L == 252) & (h.input == "return"))].i
# check("21일·가격 손실 범위", f"{RH(-worse.max()):.1f}~{RH(-worse.min()):.1f}%")
print("전체 일치" if ok else "불일치 있음"); sys.exit(0 if ok else 1)
