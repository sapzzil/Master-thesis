# -*- coding: utf-8 -*-
"""논문 그림 공통 서식(299차). 모든 그림은 본문 폭(140mm = 5.5in)으로 그려 Word에 같은 배율로 들어가게 하고,
글꼴(NanumGothic), 글자 크기, 색, 테두리, 해상도를 하나로 맞춘다.
사용: import figstyle as S; S.apply(); fig, ax = plt.subplots(figsize=(S.W, 높이)); ...; S.save(fig, "fig4_1_L1오차.png")
"""
import pathlib
import matplotlib
import matplotlib.pyplot as plt

W = 5.5  # 그림 폭(인치) = 본문 폭
# 글자 크기(pt): 본문 그림에서 실제로 인쇄되는 크기
FS = 8.5        # 기본(눈금 이름, 그림 안 글자)
FS_SMALL = 7.5  # 범례, 보조 설명
FS_TITLE = 9    # 패널 제목 (가), (나)
# 색
INK = "#222222"     # 주 데이터
MID = "#888888"     # 보조 데이터, 기준선
LIGHT = "#e6e6e6"   # 띠, 바탕
ACC = "#c0392b"     # 강조(빨강)
ACC2 = "#2f62b0"    # 두 번째 강조(파랑)
OKBAND = "#e2f0e2"  # 허용 범위 띠
SHADE = "#f4c7c3"   # 고변동성 국면 음영
# 모델 색(모델을 색으로 나눠야 하는 그림에서만)
MODEL = {"Chronos-T5": "#7f7f7f", "Chronos-2": "#2f62b0", "TimesFM": "#c0392b", "Moirai": "#2e8b57", "RW": "#222222", "GARCH-t": "#7b4f9d"}

OUT = pathlib.Path(__file__).resolve().parent.parent / "figs" / "v6"


def apply():
    import koreanize_matplotlib  # noqa: F401  (NanumGothic)
    plt.rcParams.update({
        "font.family": "NanumGothic", "axes.unicode_minus": False,
        "font.size": FS, "axes.titlesize": FS_TITLE, "axes.labelsize": FS, "xtick.labelsize": FS, "ytick.labelsize": FS,
        "legend.fontsize": FS_SMALL, "legend.frameon": False,
        "axes.titlelocation": "left", "axes.titleweight": "normal", "axes.titlepad": 4,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#444444", "axes.linewidth": 0.7,
        "xtick.color": "#444444", "ytick.color": "#444444", "xtick.major.width": 0.7, "ytick.major.width": 0.7,
        "lines.linewidth": 1.1, "lines.markersize": 4.5,
        "figure.dpi": 150, "savefig.dpi": 300, "figure.constrained_layout.use": True,
        "figure.constrained_layout.h_pad": 0.03, "figure.constrained_layout.w_pad": 0.03,
    })


def save(fig, name, tight=False):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, bbox_inches="tight" if tight else None, pad_inches=0.02, facecolor="white")
    plt.close(fig)
