# -*- coding: utf-8 -*-
"""그림 3-1(실험의 흐름) v7: figs_v6.py의 그림 3-1과 같은 틀에 오라클 모형, 평균 오차와 변동성 국면별 오차, 보정 후 분석을 넣음(315차).
사용: python3 gen/fig3_1_v7.py (05_논문작성에서) → figs/v7/fig3_1_실험흐름.png"""
import sys, pathlib, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import figstyle as S  # noqa: E402
S.apply()
S.OUT = pathlib.Path(__file__).resolve().parent.parent / "figs" / "v7"


def box(a, x, y, w, h, head, body=""):
    a.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.004,rounding_size=0.012", fc="white", ec="#333", lw=.8))
    a.text(x, y + (0.024 if body else 0), head, ha="center", va="center", fontsize=S.FS, fontweight="bold")
    if body:
        a.text(x, y - 0.026, body, ha="center", va="center", fontsize=S.FS_SMALL, linespacing=1.25)


def arr(a, x1, y1, x2, y2):
    a.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#333", lw=.8))


fig, a = plt.subplots(figsize=(S.W, 4.9)); a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
ys = [.88, .695, .51, .325, .14]; H = .15
for i, (nm, y) in enumerate(zip(["데이터", "예측", "평가", "보정", "보정 후\n평가"], ys)):
    a.add_patch(Rectangle((0, y - .0925), 1, .185, fc="#f3f3f3" if i % 2 == 0 else "white", ec="none"))
    a.text(.065, y, nm, ha="center", va="center", fontsize=S.FS, fontweight="bold", linespacing=1.2)
XA, XB, Wb = .375, .785, .38
a.text(XA, .985, "합성 데이터", ha="center", fontsize=S.FS, color="#333")
a.text(XB, .985, "실제 주식", ha="center", fontsize=S.FS, color="#333")
box(a, XA, ys[0], Wb, H, "17개 시나리오", "금융 특성 4개 × 강도 단계\n시나리오마다 시계열 100개")
box(a, XB, ys[0], Wb, H, "미국과 한국의 대형주 10종목", "2017년 1월 ~ 2026년 9월")
box(a, (XA + XB) / 2, ys[1], XB - XA + Wb, H, "다음 날 로그수익률의 80% 예측구간",
    "TSFM 4종 × 입력 조건 4개 = 실험 조건 16개, 기준 모형 RW와 GARCH-t\n합성 데이터에는 정답 분포로 구간을 산출하는 오라클 모형")
box(a, XA, ys[2], Wb, H, "캘리브레이션 오차", "평균 오차: L1과 강도 단계 (RQ1, RQ2)\n국면별 오차, 오라클 모형과 비교 (RQ2)")
box(a, XB, ys[2], Wb, H, "캘리브레이션 오차, 분위수 손실", "RW와 비교 (RQ1)\n평균 오차를 L1과 대조 (RQ2)")
box(a, (XA + XB) / 2, ys[3], XB - XA + Wb, H, "같은 예측구간에 적응형 콘포멀 예측 적용", "제로샷 예측은 그대로 두고 구간의 폭만 조정, 기준 모형과 오라클 모형에도 같은 보정")
box(a, (XA + XB) / 2, ys[4], XB - XA + Wb, H, "보정 후 캘리브레이션 오차 (RQ3)",
    "보정의 세 부분 비교, 구간 폭과 interval score, 변동성 국면별 오차,\n하한 아래와 상한 위로 벗어난 날의 비율, 같은 보정을 한 기준 모형과 비교")
for x in (XA, XB):
    for k in range(4):
        arr(a, x, ys[k] - H / 2, x, ys[k + 1] + H / 2)
S.save(fig, "fig3_1_실험흐름.png")
