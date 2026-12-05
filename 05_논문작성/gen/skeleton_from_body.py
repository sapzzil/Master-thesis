import subprocess, sys; subprocess.run([sys.executable, "gen/cite.py"], check=True)
"""본문(원고_v5, 인용 번호를 매긴 _build)에서 뼈대의 3단계(4~7장)와 4단계(1~7장) 표를 다시 만든다. 역할은 자동 표시."""
import re, sys
SK = "논문_뼈대.md"
files = ["04_제3장_연구설계.md", "05_제4장_캘리브레이션_평가.md", "06_제5장_요인분석.md", "07_제6장_사후보정.md", "08_제7장_결론.md"]
def parse(p):
    L = open("원고_v5/_build/" + p, encoding="utf-8").read().split("\n"); title = L[0][2:]; secs = []; cur = None
    for l in L[1:]:
        if l.startswith("## "): cur = [l[3:], []]; secs.append(cur); continue
        if l.startswith("### "): cur = [l[4:], []]; secs.append(cur); continue
        if not l.strip() or l.startswith("|") or l.startswith("!["): continue
        if l.startswith("**표") or l.startswith("**그림"):
            cur[1].append(("CAP", l, l.startswith("**그림") and ".** " in l)); continue
        if cur is None: secs.append(["장 도입 문단", [("P", l, False)]]); continue
        cur[1].append(("P", l, False))
    return title, secs
def sents(t): return [s for s in re.split(r'(?<=[다\)]\.)\s+', t) if s]
def role(i, s, last):
    if i == 0: return "메시지"
    if s.startswith("예를 들어"): return "예"
    if re.search(r"라 한다|라 하면", s): return "정의"
    if s.startswith(("따라서", "그래서")): return "결론"
    if re.search(r"\((표|그림) |\d", s): return "근거"
    if last and "장에서" in s: return "넘김"
    return "설명"
def paras(items):
    out = []; skip = False
    for k, c, inline in items:
        if k == "CAP": skip = not inline and c.startswith("**표"); continue  # 표 아래 주 문단은 뺌
        if skip: skip = False; continue
        out.append(c)
    return out
def tables(f, stage):
    title, secs = parse(f); out = [f"#### {title}", ""]
    for name, items in secs:
        ps = paras(items)
        if not ps: continue
        if stage == 3:
            out += [f"**{name}**", "", "| 문단 | 메시지 | 그림과 표 |", "|---|---|---|"]
            for n, p in enumerate(ps, 1):
                refs = ", ".join(sorted(set(re.findall(r"(?:그림|표) \d-\d", p))))
                out.append(f"| {n} | {sents(p)[0]} | {refs or '-'} |")
        else:
            out += [f"**{name}**", "", "| 문단 | 문장 | 역할 | 내용 |", "|---|---|---|---|"]
            for n, p in enumerate(ps, 1):
                ss = sents(p)
                for j, s in enumerate(ss): out.append(f"| {n if j == 0 else ''} | {j + 1} | {role(j, s, j == len(ss) - 1)} | {s} |")
        out.append("")
    return out
sk = open(SK, encoding="utf-8").read()
H47 = "### 4~7장 (255차 초안, 본문에서 정리, 확인 필요)"
i3 = sk.index(H47); j3 = sk.index("\n## 4단계.")
s3 = [H47, ""]
for f in files[1:]: s3 += tables(f, 3)
sk = sk[:i3] + "\n".join(s3) + "\n" + sk[j3:]
b4 = sk.index("## 4단계."); H1 = "### 1장 서론 (본문에서 정리, 역할은 자동 표시)"; H2 = "### 2장 이론적 배경 (본문에서 정리, 역할은 자동 표시)"
i4 = sk.index("### 1장 서론", b4)
s4 = [H1, ""] + tables("02_제1장_서론.md", 4)[2:] + ["", H2, ""] + tables("03_제2장_이론적배경.md", 4)[2:] + ["", "### 3장 연구 설계 (본문에서 정리, 역할은 자동 표시)", ""] + tables(files[0], 4)[2:] + ["", H47, ""]
for f in files[1:]: s4 += tables(f, 4)
sk = sk[:i4] + "\n".join(s4) + "\n"
open(SK, "w", encoding="utf-8").write(sk)
print("ok")
