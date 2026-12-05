# -*- coding: utf-8 -*-
"""발표 v16 새 그림(원고 v5 값만 사용). 출력: 발표/v16/figs/"""
import pathlib, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, koreanize_matplotlib  # noqa: F401
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from scipy import stats
R = pathlib.Path(__file__).resolve().parents[2]
O = R / "발표/v16/figs"; O.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"figure.dpi": 200, "font.size": 12, "axes.unicode_minus": False})
GREEN = "#e2f0e2"
COND = ["Chronos-T5 수익률 21일","Chronos-T5 가격 21일","Chronos-T5 수익률 252일","Chronos-T5 가격 252일",
        "Chronos-2 수익률 21일","Chronos-2 가격 21일","Chronos-2 수익률 252일","Chronos-2 가격 252일",
        "TimesFM 수익률 21일","TimesFM 가격 21일","TimesFM 수익률 252일","TimesFM 가격 252일",
        "Moirai 수익률 21일","Moirai 가격 21일","Moirai 수익률 252일","Moirai 가격 252일"]
def clean(ax):
    for s in ("top","right"): ax.spines[s].set_visible(False)

# s03: 같은 정규분포에서 적정, 절반 폭, 2배 폭 구간
z = np.linspace(-4,4,400); pdf = stats.norm.pdf(z)
fig, axs = plt.subplots(1,3,figsize=(10,2.8),sharey=True)
for ax,(h,t) in zip(axs,[(1.2816,"① 적정 ±1.28σ"),(0.64,"② 절반 폭 ±0.64σ"),(2.56,"③ 2배 폭 ±2.56σ")]):
    ax.plot(z,pdf,color="k",lw=1.2); m=(z>=-h)&(z<=h)
    ax.fill_between(z[m],pdf[m],color="#9ec5e8"); ax.fill_between(z[z<-h],pdf[z<-h],color="#e8a0a0")
    ax.set_title(t,fontsize=12); ax.set_yticks([]); ax.set_xticks([-2,0,2],["-2σ","0","2σ"]); clean(ax); ax.spines["left"].set_visible(False)
fig.legend(handles=[Patch(fc="#9ec5e8",label="80% 예측구간"),Patch(fc="#e8a0a0",label="하한(VaR 10%)보다 낮은 부분")],loc="lower center",ncol=2,frameon=False,fontsize=11)
fig.tight_layout(rect=(0,.1,1,1)); fig.savefig(O/"s03_구간예시.png"); plt.close()

# s11: RW 대비 분위수 손실 개선율(표 4-1)
v=[-1.7,-5.5,+0.1,-0.8,-7.3,-5.9,+0.9,-3.2,-4.7,-9.8,-0.1,-3.7,-3.8,-7.9,+0.3,-2.2]
judge=["RW","RW","없음","RW","RW","RW","작음","RW","RW","RW","없음","RW","RW","RW","없음","RW"]
col={"RW":"#555","없음":"#bbb","작음":"#bbb"}
fig,ax=plt.subplots(figsize=(8.2,6.2)); y=np.arange(16)[::-1]
ax.axvspan(-2,2,color=GREEN,zorder=0); ax.axvline(0,color="#777",lw=.8)
ax.barh(y,v,color=[col[j] for j in judge],height=.65,zorder=2)
for yy,vv in zip(y,v): ax.text(vv+(-.25 if vv<0 else .25),yy,f"{vv:+.1f}",va="center",ha="right" if vv<0 else "left",fontsize=10)
ax.set_yticks(y,COND,fontsize=10.5); ax.set_xlabel("RW 대비 분위수 손실 개선율(%)  ← RW가 나음   TSFM이 나음 →")
for b in (4,8,12): ax.axhline(16-b-.5,color="#bbb",lw=.6,ls=":")
ax.set_xlim(-12,4); clean(ax)
ax.legend(handles=[Patch(fc="#555",label="RW가 유의하게 나음(12개)"),Patch(fc="#bbb",label="차이 없음 또는 유의하나 작음(4개)"),Patch(fc=GREEN,label="허용 범위(2%) 안쪽")],loc="lower left",frameon=False,fontsize=10)
fig.tight_layout(); fig.savefig(O/"s11_RW대비.png"); plt.close()

# s12: L5 - L1(표 5-1), 특성별 16개 조건
T51={"군집":[-0.5,-0.7,0.9,-1.4,-1.0,-0.5,-1.4,-2.5,-0.9,-1.2,-0.6,0.0,-0.6,-2.0,0.0,-1.8],
     "꼬리":[2.6,2.8,2.2,1.8,0.4,1.4,2.0,3.2,1.9,1.9,0.2,0.8,2.2,2.9,0.9,1.5],
     "전환 빈도":[1.9,1.5,1.8,1.7,0.5,1.0,1.5,1.3,1.2,0.9,-0.9,0.0,1.5,1.8,0.2,0.5],
     "전환 크기":[1.0,1.2,1.4,0.6,0.2,0.2,0.9,-0.2,0.5,-0.2,-1.5,-0.8,1.2,-0.2,-0.4,-0.4]}
SIGOPP={"꼬리":{0,1,2,3,5,6,7,8,9,12,13},"전환 빈도":{0,1,2,3,8,12,13}}
SIGHYP={"군집":{7,13}}
fig,ax=plt.subplots(figsize=(8.6,5.2)); ax.axhspan(-2,2,color=GREEN,zorder=0); ax.axhline(0,color="#777",lw=.8)
rng=np.random.default_rng(1)
for i,(k,vals) in enumerate(T51.items()):
    xs=i+rng.uniform(-.18,.18,16)
    for j,(x,yv) in enumerate(zip(xs,vals)):
        if j in SIGHYP.get(k,set()): ax.plot(x,yv,"o",color="#c0392b",ms=8,zorder=3)
        elif j in SIGOPP.get(k,set()): ax.plot(x,yv,"o",color="k",ms=6,zorder=3)
        else: ax.plot(x,yv,"o",mfc="white",mec="#777",ms=6,zorder=3)
ax.set_xticks(range(4),["군집\n(H2-1)","꼬리\n(H2-2)","전환 빈도\n(H2-3)","전환 크기\n(H2-4)"]); ax.set_ylabel("L5 - L1 캘리브레이션 오차(%p)")
ax.text(3.55,-1.0,"↓ 실제값이 덜 들어감\n(가설 방향)",fontsize=10,color="#555",va="top"); ax.text(3.55,1.0,"↑ 실제값이 더 들어감",fontsize=10,color="#555")
ax.set_xlim(-.5,4.4); ax.set_ylim(-3.5,4); clean(ax)
ax.legend(handles=[Line2D([],[],marker="o",color="#c0392b",ls="",label="가설 방향, 유의하고 2%p 초과"),Line2D([],[],marker="o",color="k",ls="",label="반대 방향으로 유의"),Line2D([],[],marker="o",mfc="white",mec="#777",ls="",label="그 밖"),Patch(fc=GREEN,label="허용 범위(2%p) 안쪽")],loc="upper left",frameon=False,fontsize=9.5,ncol=2)
fig.tight_layout(); fig.savefig(O/"s12_특성강도.png"); plt.close()

# s13: 같은 분산의 정규분포와 t분포(자유도 3.56)
nu=3.56; s=np.sqrt((nu-2)/nu); x=np.linspace(-4,4,800)
pn=stats.norm.pdf(x); pt=stats.t.pdf(x/s,nu)/s; q=stats.norm.ppf(.9)
cov_t=stats.t.cdf(q/s,nu)-stats.t.cdf(-q/s,nu)
fig,ax=plt.subplots(figsize=(8.2,4.6)); ax.axvspan(-q,q,color="#eeeeee",zorder=0)
ax.plot(x,pn,color="#555",lw=2,label="정규분포"); ax.plot(x,pt,color="#c0392b",lw=2,label="t분포(꼬리 L5)")
ax.set_xlabel("표준화한 로그수익률(표준편차 단위)"); ax.set_yticks([]); clean(ax); ax.spines["left"].set_visible(False)
ax.legend(loc="upper right",frameon=False,fontsize=11)
ax.text(0,1.0,"정규분포로 만든 80% 예측구간",ha="center",va="bottom",fontsize=10.5,color="#555",transform=ax.get_xaxis_transform())
fig.tight_layout(); fig.savefig(O/"s13_꼬리.png"); plt.close()
print("t coverage in normal 80%%: %.2f" % (cov_t*100))

# s14: 특성별 강한 단계 오차(표 5-3)
T53=[(-4.6,-1.5,-2.5,-2.8,"지지"),(-5.4,-2.3,-3.2,-3.7,"지지"),(-0.9,1.0,0.4,0.2,"아님"),(-5.5,-2.6,-3.1,-3.5,"지지"),
     (0.6,1.9,1.9,1.7,"작음"),(-0.7,1.0,0.4,0.0,"작음"),(-2.7,0.6,0.0,-0.3,"지지"),(-2.5,2.9,0.4,-0.3,"지지"),
     (-3.4,-0.6,-1.5,-1.9,"지지"),(-3.9,-1.1,-2.5,-3.1,"지지"),(-1.9,-0.5,-2.0,-2.3,"아님"),(7.6,8.3,7.4,7.0,"아님"),
     (-4.2,-1.4,-2.1,-2.3,"지지"),(-4.2,0.1,-1.7,-2.7,"지지"),(0.4,2.0,1.0,0.7,"아님"),(-2.1,1.0,-0.2,-0.7,"지지")]
FC=[("군집","k","o"),("꼬리","#c0392b","s"),("전환 빈도","#2f62b0","^"),("전환 크기","#2e7d4f","D")]
fig,ax=plt.subplots(figsize=(8.6,6.2)); y=np.arange(16)[::-1]
ax.axvspan(-2,2,color=GREEN,zorder=0); ax.axvline(0,color="#777",lw=.8)
for yy,row in zip(y,T53):
    ax.plot([min(row[:4]),max(row[:4])],[yy,yy],color="#999",lw=1,zorder=1)
    for (nm,c,mk),vv in zip(FC,row[:4]): ax.plot(vv,yy,mk,color=c,ms=6,zorder=3)
    ax.text(9.3,yy,{"지지":"지지","작음":"유의하나 작음","아님":"지지 안 됨"}[row[4]],va="center",fontsize=9.5,color="k" if row[4]=="지지" else "#888")
ax.set_yticks(y,COND,fontsize=10.5); ax.set_xlabel("캘리브레이션 오차(%p, L4와 L5의 평균)"); ax.set_xlim(-7,9.2)
for b in (4,8,12): ax.axhline(16-b-.5,color="#bbb",lw=.6,ls=":")
clean(ax); ax.legend(handles=[Line2D([],[],marker=mk,color=c,ls="",label=nm) for nm,c,mk in FC],loc="lower left",frameon=False,fontsize=10,ncol=4,bbox_to_anchor=(0,-.18))
fig.tight_layout(); fig.savefig(O/"s14_특성비교.png"); plt.close()
