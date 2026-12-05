# -*- coding: utf-8 -*-
"""발표 v18 그림(s11~s14)을 논문 그림과 같은 서식(gen/figstyle.py)으로 다시 그림(300차). 값은 figs_v16.py와 같음(원고 표 4-1, 5-1, 5-2).
출력: 발표/v18/figs/"""
import sys, pathlib, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from scipy import stats
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import figstyle as S  # noqa: E402
S.apply()
R = pathlib.Path(__file__).resolve().parents[2]
O = R / "발표/v18/figs"; O.mkdir(parents=True, exist_ok=True)
GREEN = S.OKBAND
COND = ["Chronos-T5 수익률 21일","Chronos-T5 가격 21일","Chronos-T5 수익률 252일","Chronos-T5 가격 252일",
        "Chronos-2 수익률 21일","Chronos-2 가격 21일","Chronos-2 수익률 252일","Chronos-2 가격 252일",
        "TimesFM 수익률 21일","TimesFM 가격 21일","TimesFM 수익률 252일","TimesFM 가격 252일",
        "Moirai 수익률 21일","Moirai 가격 21일","Moirai 수익률 252일","Moirai 가격 252일"]
def clean(ax): pass
def save(fig, name):
    fig.savefig(O/name, facecolor="white"); plt.close(fig)

# s11: RW 대비 분위수 손실 개선율(표 4-1)
v=[-1.7,-5.5,+0.1,-0.8,-7.3,-5.9,+0.9,-3.2,-4.7,-9.8,-0.1,-3.7,-3.8,-7.9,+0.3,-2.2]
judge=["RW","RW","없음","RW","RW","RW","작음","RW","RW","RW","없음","RW","RW","RW","없음","RW"]
col={"RW":S.ACC2,"없음":"#a9bfe3","작음":"#a9bfe3"}
fig,ax=plt.subplots(figsize=(S.W,4.2)); y=np.arange(16)[::-1]
ax.axvspan(-2,2,color=GREEN,zorder=0); ax.axvline(0,color=S.MID,lw=.7)
ax.barh(y,v,color=[col[j] for j in judge],height=.65,zorder=2)
for yy,vv in zip(y,v): ax.text(vv+(-.25 if vv<0 else .25),yy,f"{vv:+.1f}",va="center",ha="right" if vv<0 else "left",fontsize=S.FS_SMALL)
ax.set_yticks(y,COND); ax.tick_params(axis="y",length=0); ax.set_xlabel("RW 대비 분위수 손실 개선율(%)  ← RW가 나음   TSFM이 나음 →")
for b in (4,8,12): ax.axhline(16-b-.5,color="#bbb",lw=.6,ls=":")
ax.set_xlim(-12,4); clean(ax)
fig.legend(handles=[Patch(fc=S.ACC2,label="RW가 유의하게 나음(12개)"),Patch(fc="#a9bfe3",label="차이 없음 또는 유의하나 작음(4개)"),Patch(fc=GREEN,label="허용 범위(2%) 안쪽")],loc="outside lower center",ncol=3,frameon=False)
save(fig,"s11_RW대비.png")

# s12: L5 - L1(표 5-1), 특성별 16개 조건
T51={"군집":[-0.5,-0.7,0.9,-1.4,-1.0,-0.5,-1.4,-2.5,-0.9,-1.2,-0.6,0.0,-0.6,-2.0,0.0,-1.8],
     "꼬리":[2.6,2.8,2.2,1.8,0.4,1.4,2.0,3.2,1.9,1.9,0.2,0.8,2.2,2.9,0.9,1.5],
     "전환 빈도":[1.9,1.5,1.8,1.7,0.5,1.0,1.5,1.3,1.2,0.9,-0.9,0.0,1.5,1.8,0.2,0.5],
     "전환 크기":[1.0,1.2,1.4,0.6,0.2,0.2,0.9,-0.2,0.5,-0.2,-1.5,-0.8,1.2,-0.2,-0.4,-0.4]}
SIGOPP={"꼬리":{0,1,2,3,5,6,7,8,9,12,13},"전환 빈도":{0,1,2,3,8,12,13}}
SIGHYP={"군집":{7,13}}
fig,ax=plt.subplots(figsize=(S.W,3.6)); ax.axhspan(-2,2,color=GREEN,zorder=0); ax.axhline(0,color=S.MID,lw=.7)
rng=np.random.default_rng(1)
for i,(k,vals) in enumerate(T51.items()):
    xs=i+rng.uniform(-.18,.18,16)
    for j,(x,yv) in enumerate(zip(xs,vals)):
        if j in SIGHYP.get(k,set()): ax.plot(x,yv,"o",color=S.ACC,ms=5.5,zorder=3)
        elif j in SIGOPP.get(k,set()): ax.plot(x,yv,"o",color="k",ms=4.5,zorder=3)
        else: ax.plot(x,yv,"o",mfc="white",mec="#777",ms=4.5,zorder=3)
ax.set_xticks(range(4),["군집\n(H2-1)","꼬리\n(H2-2)","전환 빈도\n(H2-3)","전환 크기\n(H2-4)"]); ax.set_ylabel("L5 - L1 캘리브레이션 오차(%p)")
ax.text(3.55,-1.0,"↓ 실제값이 덜 들어감\n(가설 방향)",color="#555",va="top",fontsize=S.FS_SMALL); ax.text(3.55,1.0,"↑ 실제값이 더 들어감",color="#555",fontsize=S.FS_SMALL)
ax.set_xlim(-.5,4.4); ax.set_ylim(-3.5,4); clean(ax)
ax.legend(handles=[Line2D([],[],marker="o",color=S.ACC,ls="",label="가설 방향, 유의하고 2%p 초과"),Line2D([],[],marker="o",color="k",ls="",label="반대 방향으로 유의"),Line2D([],[],marker="o",mfc="white",mec="#777",ls="",label="그 밖"),Patch(fc=GREEN,label="허용 범위(2%p) 안쪽")],loc="upper left",frameon=False,ncol=2)
save(fig,"s12_특성강도.png")

# s13: 같은 분산의 정규분포와 t분포(자유도 3.56)
nu=3.56; s=np.sqrt((nu-2)/nu); x=np.linspace(-4,4,800)
pn=stats.norm.pdf(x); pt=stats.t.pdf(x/s,nu)/s; q=stats.norm.ppf(.9)
cov_t=stats.t.cdf(q/s,nu)-stats.t.cdf(-q/s,nu)
fig,ax=plt.subplots(figsize=(S.W,3.0)); ax.axvspan(-q,q,color=S.LIGHT,zorder=0,lw=0)
ax.plot(x,pn,color=S.MID,lw=1.3,label="정규분포"); ax.plot(x,pt,color=S.ACC,lw=1.3,label="t분포(꼬리 L5)")
ax.set_xlabel("표준화한 로그수익률(표준편차 단위)"); ax.set_yticks([]); clean(ax); ax.spines["left"].set_visible(False)
ax.legend(loc="upper right",frameon=False)
ax.text(0,1.0,"정규분포로 만든 80% 예측구간",ha="center",va="bottom",color="#555",fontsize=S.FS_SMALL,transform=ax.get_xaxis_transform())
save(fig,"s13_꼬리.png")
print("t coverage in normal 80%%: %.2f" % (cov_t*100))

# s14: 특성별 강한 단계 오차(표 5-2)
T53=[(-4.6,-1.5,-2.5,-2.8,"지지"),(-5.4,-2.3,-3.2,-3.7,"지지"),(-0.9,1.0,0.4,0.2,"아님"),(-5.5,-2.6,-3.1,-3.5,"지지"),
     (0.6,1.9,1.9,1.7,"작음"),(-0.7,1.0,0.4,0.0,"작음"),(-2.7,0.6,0.0,-0.3,"지지"),(-2.5,2.9,0.4,-0.3,"지지"),
     (-3.4,-0.6,-1.5,-1.9,"지지"),(-3.9,-1.1,-2.5,-3.1,"지지"),(-1.9,-0.5,-2.0,-2.3,"아님"),(7.6,8.3,7.4,7.0,"아님"),
     (-4.2,-1.4,-2.1,-2.3,"지지"),(-4.2,0.1,-1.7,-2.7,"지지"),(0.4,2.0,1.0,0.7,"아님"),(-2.1,1.0,-0.2,-0.7,"지지")]
FC=[("군집","k","o"),("꼬리",S.ACC,"s"),("전환 빈도",S.ACC2,"^"),("전환 크기","#2e8b57","D")]
fig,ax=plt.subplots(figsize=(S.W,4.2)); y=np.arange(16)[::-1]
ax.axvspan(-2,2,color=GREEN,zorder=0); ax.axvline(0,color=S.MID,lw=.7)
for yy,row in zip(y,T53):
    ax.plot([min(row[:4]),max(row[:4])],[yy,yy],color="#999",lw=1,zorder=1)
    for (nm,c,mk),vv in zip(FC,row[:4]): ax.plot(vv,yy,mk,color=c,ms=4.5,zorder=3)
    ax.text(9.3,yy,{"지지":"지지","작음":"유의하나 작음","아님":"지지 안 됨"}[row[4]],va="center",color="k" if row[4]=="지지" else "#888",fontsize=S.FS_SMALL)
ax.set_yticks(y,COND); ax.tick_params(axis="y",length=0); ax.set_xlabel("캘리브레이션 오차(%p, L4와 L5의 평균)"); ax.set_xlim(-7,9.2)
for b in (4,8,12): ax.axhline(16-b-.5,color="#bbb",lw=.6,ls=":")
clean(ax); fig.legend(handles=[Line2D([],[],marker=mk,color=c,ls="",label=nm) for nm,c,mk in FC],loc="outside lower center",frameon=False,ncol=4)
save(fig,"s14_특성비교.png")
