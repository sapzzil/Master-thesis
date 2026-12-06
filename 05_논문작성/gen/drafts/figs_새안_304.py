import sys, pathlib
GEN = pathlib.Path("/home/claude/master-thesis/05_논문작성/gen")
src = (GEN / "figs_v6.py").read_text(encoding="utf-8")
head = src.split("# ---------------- 그림 2-1")[0]
__file__ = str(GEN / "figs_v6.py")
exec(compile(head, "head", "exec"))
S.OUT = pathlib.Path(sys.argv[1])
TS16 = [(m, L, k) for m in TS for L, k in CONDS]

# ---- 그림 4-1 새 안: L1만 ----
ROWS1 = ROWS + [("oracle", 0, "-")]
fig, ax = plt.subplots(figsize=(S.W, 4.0))
cond_axes(ax, ROWS1)
for i, (m, L_, k) in enumerate(ROWS1):
    g = syn[(syn.model == m) & (syn.L == L_) & (syn.input == k)]
    l1 = g[g.scenario == "L1"].e.iloc[0]; y = len(ROWS1) - 1 - i
    ax.plot(l1, y, "o", color=S.INK, ms=5, zorder=3)
ax.set_yticks(range(len(ROWS1)), [lab(*r_) for r_ in ROWS1][::-1])
fig.legend(handles=[Line2D([], [], marker="o", color=S.INK, ls="", ms=5, label="L1(특성 없음)의 캘리브레이션 오차"),
                    Patch(fc=S.OKBAND, label="허용 범위(2%p) 안쪽")], loc="outside lower center", ncol=2)
S.save(fig, "fig4_1_새안.png")

# ---- 그림 4-2 새 안: 미국·한국 표시 뺌 ----
fig, ax = plt.subplots(figsize=(S.W, 4.0))
cond_axes(ax, ROWS)
for i, (m, L_, k) in enumerate(ROWS):
    y = len(ROWS) - 1 - i
    st = stock[(stock.model == m) & (stock.L == L_) & (stock.input == k)].iloc[0, 3:].astype(float)
    st = (st - .8) * 100
    ax.plot([st.min(), st.max()], [y, y], color="#bbbbbb", lw=2.4, solid_capstyle="butt", zorder=1)
    g = real[(real.model == m) & (real.L == L_) & (real.input == k)].set_index("panel")
    ax.plot(g.loc["ALL", "e"], y, "o", color=S.INK, ms=5, zorder=4)
ax.set_yticks(range(len(ROWS)), [lab(*r_) for r_ in ROWS][::-1])
fig.legend(handles=[Line2D([], [], marker="o", color=S.INK, ls="", ms=5, label="10종목 전체의 캘리브레이션 오차"),
                    Line2D([], [], color="#bbbbbb", lw=2.4, label="종목별 오차의 최솟값~최댓값"),
                    Patch(fc=S.OKBAND, label="허용 범위(2%p) 안쪽")], loc="outside lower center", ncol=3)
S.save(fig, "fig4_2_새안.png")

# ---- 그림 5-2 새 안: 조건마다 17개 시나리오를 특성별로 ----
FEAT = [("CL", "군집", S.ACC), ("TL", "꼬리", S.ACC2), ("RF", "전환 빈도", "#2e8b57"), ("RS", "전환 크기", "#c77c0e")]
ALPH = {2: .30, 3: .50, 4: .75, 5: 1.0}
fig, ax = plt.subplots(figsize=(S.W, 5.0))
ax.axvspan(-2, 2, color=S.OKBAND, zorder=0, lw=0); ax.axvline(0, color=S.MID, lw=.7, zorder=1)
n = len(TS16)
for b in (4, 8, 12):
    ax.axhline(n - b - .5, color="#bbbbbb", lw=.5, ls=":")
for i, (m, L_, k) in enumerate(TS16):
    y = n - 1 - i
    g = syn[(syn.model == m) & (syn.L == L_) & (syn.input == k)].set_index("scenario").e
    ax.plot([g["L1"]] * 2, [y - .38, y + .38], color=S.INK, lw=1.6, zorder=4)
    for j, (code, nm, col) in enumerate(FEAT):
        yy = y + .27 - j * .18
        xs = [g[f"{code}_L{l}"] for l in (2, 3, 4, 5)]
        ax.plot([min(xs + [g["L1"]]), max(xs + [g["L1"]])], [yy, yy], color=col, lw=.5, alpha=.5, zorder=2)
        for l, x in zip((2, 3, 4, 5), xs):
            ax.plot(x, yy, "o", ms=3.2, color=col, alpha=ALPH[l], mec="none", zorder=3)
ax.set_xlim(-7, 10); ax.set_ylim(-.7, n - .3)
ax.set_yticks(range(n), [lab(*r_) for r_ in TS16][::-1]); ax.tick_params(axis="y", length=0)
ax.set_xlabel("캘리브레이션 오차(%p)")
h = [Line2D([], [], color=S.INK, lw=1.6, label="L1(특성 없음)")]
h += [Line2D([], [], marker="o", color=c, ls="", ms=4, label=nm) for _, nm, c in FEAT]
h += [Line2D([], [], marker="o", color="#666", alpha=a, ls="", ms=4, label=f"L{l}") for l, a in ALPH.items()]
h += [Patch(fc=S.OKBAND, label="허용 범위(2%p) 안쪽")]
top = h[:5]; bot = h[5:]
h = [x for pair in zip(top, bot) for x in pair]
fig.legend(handles=h, loc="outside lower center", ncol=5)
S.save(fig, "fig5_2_새안.png")

# ---- 그림 6-1 새 안: 두 패널 모두 빈 점=보정 전, 찬 점=보정 후 ----
fig, axs = plt.subplots(1, 2, figsize=(S.W, 4.3), sharey=True)
for ax, ttl in zip(axs, ["(가) 합성 데이터(L1)", "(나) 실제 10종목"]):
    cond_axes(ax, ROWS); ax.set_title(ttl)
for i, (m, L_, k) in enumerate(ROWS):
    y = len(ROWS) - 1 - i
    g = syn[(syn.model == m) & (syn.L == L_) & (syn.input == k)].set_index("scenario").e
    c = cal[(cal.model == m) & (cal.L == L_) & (cal.input == k)].set_index("scenario").ce
    axs[0].plot([g.min(), g.max()], [y, y], color="#cfcfcf", lw=.9, zorder=1)
    axs[0].plot([c.min(), c.max()], [y, y], color=S.INK, lw=.9, zorder=2)
    axs[0].plot(g["L1"], y, "o", mfc="white", mec=S.INK, ms=4.5, mew=.8, zorder=3)
    axs[0].plot(c["L1"], y, "o", color=S.INK, ms=4.5, zorder=4)
    rr = real[(real.model == m) & (real.L == L_) & (real.input == k) & (real.panel == "ALL")].iloc[0]
    axs[1].plot([(rr.cal_lo90 - .8) * 100, (rr.cal_hi90 - .8) * 100], [y, y], color=S.INK, lw=.9)
    axs[1].plot(rr.e, y, "o", mfc="white", mec=S.INK, ms=4.5, mew=.8)
    axs[1].plot(rr.ce, y, "o", color=S.INK, ms=4.5)
axs[0].set_yticks(range(len(ROWS)), [lab(*r_) for r_ in ROWS][::-1]); axs[1].tick_params(axis="y", left=False)
fig.legend(handles=[Line2D([], [], marker="o", mfc="white", mec=S.INK, ls="", ms=4.5, label="보정 전"),
                    Line2D([], [], marker="o", color=S.INK, ls="", ms=4.5, label="보정 후"),
                    Line2D([], [], color="#cfcfcf", lw=.9, label="(가) 보정 전 17개 시나리오 범위"),
                    Line2D([], [], color=S.INK, lw=.9, label="(가) 보정 후 범위, (나) 90% 신뢰구간"),
                    Patch(fc=S.OKBAND, label="허용 범위(2%p) 안쪽")], loc="outside lower center", ncol=3)
S.save(fig, "fig6_1_새안.png")
print("ok")
