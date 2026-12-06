import re, os, shutil, sys
X = sys.argv[1]
def emw(ch):
    c=ord(ch)
    if 0xAC00<=c<=0xD7A3: return 1.0
    if ch==' ': return .28
    if ch.isdigit(): return .56
    if 'A'<=ch<='Z': return .66
    if 'a'<=ch<='z': return .54
    if ch in ".,:;()'\"·-": return .34
    return .7
def tw(t): return sum(emw(c) for c in t)
def split(text, w, pt):
    cap=w*72/pt*0.9
    if tw(text)<=cap: return [text]
    tok=text.split(' '); n=len(tok); wt=[tw(t) for t in tok]
    def lw(i,j): return sum(wt[i:j])+.28*(j-i-1)
    lines=max(1,-(-int(tw(text)*100)//int(cap*100))); target=tw(text)/lines
    best=[0]+[1e18]*n; prev=[0]*(n+1)
    for j in range(1,n+1):
        for i in range(j):
            w_=lw(i,j)
            if w_>cap and j-i>1: continue
            c=best[i]+(w_-target)**2+(50 if j==n and j-i==1 else 0)
            if c<best[j]: best[j]=c; prev[j]=i
    cuts=[]; j=n
    while j>0: cuts.insert(0,(prev[j],j)); j=prev[j]
    return [' '.join(tok[a:b]) for a,b in cuts]
def esc(t): return t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def ptext(p): return re.sub(r'\s+','',''.join(re.findall(r'<a:t>([^<]*)</a:t>',p)))
def newp(p, texts, w, pt):
    ppr=re.search(r'<a:pPr\b[^>]*?(?:/>|>.*?</a:pPr>)',p,re.S); ppr=ppr.group(0) if ppr else '<a:pPr eaLnBrk="0"/>'
    rpr=re.search(r'<a:rPr\b[^>]*?(?:/>|>.*?</a:rPr>)',p,re.S); rpr=rpr.group(0) if rpr else '<a:rPr lang="ko-KR"/>'
    endp=re.search(r'<a:endParaRPr\b[^>]*?(?:/>|>.*?</a:endParaRPr>)',p,re.S); endp=endp.group(0) if endp else ''
    out=[]
    for t in texts:
        segs=split(t,w,pt)
        br='<a:br>'+rpr+'</a:br>'
        body=br.join('<a:r>'+rpr+'<a:t>'+esc(s)+'</a:t></a:r>' for s in segs)
        out.append('<a:p>'+ppr+body+endp+'</a:p>')
    return ''.join(out)
def repl(slide, key, texts, w, pt):
    f=f'{X}/ppt/slides/slide{slide}.xml'; s=open(f,encoding='utf8').read()
    ps=re.findall(r'<a:p>.*?</a:p>',s,re.S); k=re.sub(r'\s+','',key)
    hit=[p for p in ps if k in ptext(p)]
    assert len(hit)==1,(slide,key,len(hit))
    s=s.replace(hit[0],newp(hit[0],texts,w,pt),1); open(f,'w',encoding='utf8').write(s)
# 11쪽 메모
repl(11,'오래 보면 구간 밖 비율이',['날마다 이렇게 조정하면, 평가 기간 전체로 보아 구간 밖으로 나간 날의 비율이 목표인 20%에 가까워진다'],4.43,14)
# 12쪽 메모: 판정 한 줄을 세 줄로
repl(12,'유의하고 허용 범위를 넘으면 지지',['지지: 가설 방향으로 유의하고, 차이가 허용 범위를 넘음','유의하나 작음: 가설 방향으로 유의하지만, 차이가 허용 범위 안','반대 방향: 가설과 반대 방향으로 유의'],4.53,13.5)
# 14쪽 메모
repl(14,'덜 들어가는 방향이었지만',['L5에서 실제값이 덜 들어간 조건도 있었지만, 허용 범위를 넘은 것은 2개 조건(−2.5, −2.0%p)뿐이었다'],2.98,12)
repl(14,'점 하나가 TSFM 실험 조건 하나이다',['점 하나가 TSFM 실험 조건 하나이다. 세로축은 L5의 오차에서 L1의 오차를 뺀 값으로, 오차는 들어간 비율 − 80%이므로 음수이면 L5에서 실제값이 덜 들어간 것이다'],5.9,10.5)
shutil.copy('/home/claude/master-thesis/05_논문작성/발표/v20/figs/s12_특성강도_v2.png', f'{X}/ppt/media/image10.png')
# 메모 지우기(반영 끝)
for i in (11,12,14):
    f=f'{X}/ppt/slides/_rels/slide{i}.xml.rels'; s=open(f).read()
    s=re.sub(r'<Relationship[^>]*comments/comment\d+\.xml"/>','',s); open(f,'w').write(s)
for i in (1,2,3): os.remove(f'{X}/ppt/comments/comment{i}.xml')
os.rmdir(f'{X}/ppt/comments')
f=f'{X}/[Content_Types].xml'; s=open(f).read(); s=re.sub(r'<Override PartName="/ppt/comments/comment\d+\.xml"[^>]*/>','',s); open(f,'w').write(s)
print('ok')
