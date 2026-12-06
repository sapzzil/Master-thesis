# -*- coding: utf-8 -*-
"""pptx의 모든 문단에 eaLnBrk="0"을 넣어 한글이 어절(띄어쓰기) 단위로만 줄바꿈되게 한다.
(PowerPoint 기본값은 한글 낱자 단위로 끊음.) 사용: python3 gen/deck/korean_wrap.py 파일.pptx"""
import re, sys, zipfile, shutil, tempfile, os
src = sys.argv[1]
tmp = tempfile.mktemp(suffix=".pptx")
with zipfile.ZipFile(src) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
    n = 0
    for it in zi.infolist():
        data = zi.read(it.filename)
        if re.match(r"ppt/(slides|slideLayouts|slideMasters|notesSlides)/[^/]+\.xml$", it.filename):
            s = data.decode("utf-8")
            def fix_ppr(m):
                tag = m.group(0)
                if "eaLnBrk=" in tag: return re.sub(r'eaLnBrk="\d"', 'eaLnBrk="0"', tag)
                return tag.replace("<a:pPr", '<a:pPr eaLnBrk="0"', 1)
            s = re.sub(r"<a:pPr\b[^>]*?/?>", fix_ppr, s)
            # ⏎ 표시를 소프트 줄바꿈(<a:br>)으로: 같은 rPr로 run을 나눈다
            def br(m):
                rpr, txt = m.group(1), m.group(2)
                parts = txt.split("⏎")
                rp = rpr if rpr else ""
                return ("</a:t></a:r><a:br>" + rp + "</a:br><a:r>" + rp + "<a:t>").join(parts).join(["<a:r>" + rp + "<a:t>", "</a:t></a:r>"])
            s = re.sub(r"<a:r>(<a:rPr\b[^>]*?(?:/>|>(?:(?!</a:rPr>|<a:r>).)*</a:rPr>))?<a:t>([^<]*⏎[^<]*)</a:t></a:r>", br, s, flags=re.S)
            # pPr가 없는 문단에 추가
            s, k = re.subn(r"<a:p>(?!<a:pPr)", '<a:p><a:pPr eaLnBrk="0"/>', s)
            n += k
            data = s.encode("utf-8")
        zo.writestr(it, data)
shutil.move(tmp, src); print("eaLnBrk=0 적용:", src)
