# 7장 숫자가 4~6장 원고(결과 파일과 대조를 마친 것)에 같은 값으로 있는지 확인한다. 없는 것은 따로 표시.
import re
from pathlib import Path
D = Path(__file__).resolve().parents[1]/"원고_v5"
ch7 = (D/"08_제7장_결론.md").read_text(encoding="utf-8")
body = "".join((D/f).read_text(encoding="utf-8") for f in ["05_제4장_캘리브레이션_평가.md", "06_제5장_요인분석.md", "07_제6장_사후보정.md"])
OLD = ["21.7", "−10.2%p", "−15.2", "−2.5, −2.0", "+0.2~+3.2"]  # 반올림·재계산 전 값
tok = re.compile(r"[−+]?\d+(?:\.\d+)?(?:~[−+]?\d+(?:\.\d+)?)?(?:%p|%|배)")
miss = []
for t in sorted(set(tok.findall(ch7))):
    if t not in body: miss.append(t)
print("4~6장에 그대로 없는 값:", miss)
print("옛 값 남음:", [o for o in OLD if o in ch7])
