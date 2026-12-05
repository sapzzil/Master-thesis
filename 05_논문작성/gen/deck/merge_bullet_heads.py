"""pptxgenjs는 런마다 불릿 문단을 나누므로, 굵은 머리 런(끝이 두 칸 공백)만 있는 불릿 문단을 다음 문단의 본문과 한 문단으로 합친다.
사용: python3 merge_bullet_heads.py deck.pptx"""
import re, sys, zipfile, shutil
src = sys.argv[1]; tmp = src + ".tmp"
HEAD = r'(<a:r><a:rPr[^>]*b="1"[^>]*>(?:(?!</a:r>).)*?<a:t>[^<]*  </a:t></a:r>)'
P = re.compile(HEAD + r'<a:endParaRPr[^>]*/></a:p><a:p><a:pPr(?:(?!</a:pPr>).)*</a:pPr>', re.S)
n = 0
with zipfile.ZipFile(src) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
    for it in zi.infolist():
        if it.filename.endswith("/"): continue
        d = zi.read(it.filename)
        if re.match(r"ppt/slides/slide\d+\.xml$", it.filename):
            x = d.decode("utf-8"); x, k = P.subn(lambda m: m.group(1), x); n += k; d = x.encode("utf-8")
        zo.writestr(it, d)
shutil.move(tmp, src); print("merged", n)
