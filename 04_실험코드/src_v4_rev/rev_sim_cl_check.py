# 독립 재현: 군집(GARCH) 정답 구간에 CQR-r 보정(γ=0, 0.05)을 걸었을 때 σ 5분위별 포함률
import numpy as np, math
rng=np.random.default_rng(0); S=0.0211; z9=1.2815515655446004
def run(ab,g,nser=400,neps=5):
    a_,b_=0.1*ab,0.9*ab; w=S*S*(1-ab)
    sig_all=[];cov_all=[]
    for _ in range(nser):
        T=300+80*neps; s2=S*S; r=0; sig=np.empty(T); y=np.empty(T)
        for t in range(T):
            s2=w+a_*r*r+b_*s2; sig[t]=math.sqrt(s2); r=sig[t]*rng.standard_normal(); y[t]=r
        for e in range(neps):
            st=300+80*e; hist=[]; a=0.2
            for d in range(80):
                t=st+d; lo,hi=-z9*sig[t],z9*sig[t]; wd=hi-lo
                if d>=20:
                    n=len(hist); k=math.ceil((n+1)*(1-a)); q=sorted(hist)[-1] if k>n else sorted(hist)[k-1]
                    L,H=lo-q*wd,hi+q*wd; c=float(L<=y[t]<=H)
                    sig_all.append(sig[t]); cov_all.append(c)
                    if g>0: a=min(max(a-g*((1-c)-0.2),0.02),0.5)
                hist.append(max(lo-y[t],y[t]-hi)/wd)
    sig_all=np.array(sig_all);cov_all=np.array(cov_all)
    qs=np.quantile(sig_all,[.2,.4,.6,.8]); qi=np.searchsorted(qs,sig_all)
    cv=[cov_all[qi==i].mean()*100 for i in range(5)]
    return round(cov_all.mean()*100,1),[round(x,1) for x in cv],round(cv[0]-cv[4],1)
for L,ab in [('L2',0.4731),('L3',0.9462),('L4',0.9820),('L5',0.9957)]:
    print(L,'γ=0',run(ab,0),' γ=0.05',run(ab,0.05))
