# -*- coding: utf-8 -*-
"""그림 6-2(338차): 군집 데이터에서 오라클 모형 구간의 변동성 5분위별 포함 비율, 보정 전과 보정 후.
데이터: 04_실험코드/results_v4_rev/H_aci_mechanism_CL.csv. 사용: python3 gen/fig6_2_v7.py (05_논문작성에서) → figs/v7/"""
import sys, pathlib
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import figstyle as S  # noqa: E402
S.apply(); S.OUT = pathlib.Path(__file__).resolve().parent.parent / "figs" / "v7"
R = pathlib.Path(__file__).resolve().parents[2]
d = pd.read_csv(R / "04_실험코드/results_v4_rev/H_aci_mechanism_CL.csv")
fig, axes = plt.subplots(1, 4, figsize=(S.W, 2.3), sharey=True)
for ax, (_, r), lab in zip(axes, d.iterrows(), ["(가) 군집 L2", "(나) 군집 L3", "(다) 군집 L4", "(라) 군집 L5"]):
    q = range(1, 6)
    ax.axhline(80, color=S.MID, lw=0.7, ls=":")
    ax.plot(q, [r[f"raw_cov_q{i}"] for i in q], "o-", color=S.MID, mfc="white", label="보정 전")
    ax.plot(q, [r[f"cqrr_aci_cov_q{i}"] for i in q], "o-", color=S.INK, label="보정 후")
    ax.set_title(lab); ax.set_xticks(list(q)); ax.set_ylim(64, 92)
    ax.set_xlabel("변동성 5분위")
axes[0].set_ylabel("실제값이 구간에 들어간 비율(%)")
h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.12))
S.save(fig, "fig6_2_군집_오라클_분위.png", tight=True)
