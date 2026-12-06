# -*- coding: utf-8 -*-
"""(305차) 발표 14쪽 그림 s12를 사용자 메모("덜 들어가는 방향이 뭐야?", "덜 들어가면 오차가 줄어?")에 맞춰 축 이름·범례·화살표 글을 풀어 다시 그림. 원래: 발표 v18 그림(s11~s14)을 논문 그림과 같은 서식(gen/figstyle.py)으로 다시 그림(300차). 값은 figs_v16.py와 같음(원고 표 4-1, 5-1, 5-2).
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
O = R / "발표/v20/figs"; O.mkdir(parents=True, exist_ok=True)
GREEN = S.OKBAND
COND = ["Chronos-T5 수익률 21일","Chronos-T5 가격 21일","Chronos-T5 수익률 252일","Chronos-T5 가격 252일",
        "Chronos-2 수익률 21일","Chronos-2 가격 21일","Chronos-2 수익률 252일","Chronos-2 가격 252일",
        "TimesFM 수익률 21일","TimesFM 가격 21일","TimesFM 수익률 252일","TimesFM 가격 252일",
        "Moirai 수익률 21일","Moirai 가격 21일","Moirai 수익률 252일","Moirai 가격 252일"]
def clean(ax): pass
def save(fig, name):
    fig.savefig(O/name, facecolor="white"); plt.close(fig)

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
ax.set_xticks(range(4),["군집\n(H2-1)","꼬리\n(H2-2)","전환 빈도\n(H2-3)","전환 크기\n(H2-4)"]); ax.set_ylabel("L5의 오차 − L1의 오차(%p)")
ax.text(3.55,-1.0,"↓ L5에서 실제값이\n덜 들어감(가설 방향)",color="#555",va="top",fontsize=S.FS_SMALL); ax.text(3.55,1.0,"↑ L5에서 실제값이\n더 들어감",color="#555",fontsize=S.FS_SMALL)
ax.set_xlim(-.5,4.4); ax.set_ylim(-3.5,4); clean(ax)
ax.legend(handles=[Line2D([],[],marker="o",color=S.ACC,ls="",label="덜 들어감, 유의하고 2%p 초과"),Line2D([],[],marker="o",color="k",ls="",label="더 들어감, 유의"),Line2D([],[],marker="o",mfc="white",mec="#777",ls="",label="그 밖"),Patch(fc=GREEN,label="허용 범위(2%p) 안쪽")],loc="upper left",frameon=False,ncol=2)
save(fig,"s12_특성강도_v2.png")

