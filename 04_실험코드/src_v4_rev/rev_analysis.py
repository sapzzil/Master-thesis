# -*- coding: utf-8 -*-
"""
rev_analysis.py — rev_calibrate.py 결과로 심사 의견 대응 표를 만든다 (CPU).
  A  보정 방법 비교(ablation): 포함률·오차·90% 신뢰구간(기존 H3와 같은 부트스트랩)·하방/상방 이탈률·폭·interval score
     합성(시나리오별, 계열 부트스트랩) / 실제(10종목 전체, 달 부트스트랩)
  C  보정 후 TSFM 대 RW(같은 과거 길이)·GARCH-t의 interval score — 종목·날짜 짝, 달별 평균 차이 t검정, Holm (기존 T7·b4와 같은 방식)
  D  국면별 포함률 — 실제: 종목·달의 실현 변동성 5분위(기존 b3와 같은 정의), 합성: 국면 전환 시나리오의 참 국면
interval score(80%) = 폭 + (2/0.2)·(하한 아래 거리) + (2/0.2)·(상한 위 거리)   (03의 wis와 같은 식)
"""
import argparse
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src_v4"))
import config_v4 as C  # noqa: E402

RNG = np.random.default_rng(C.BOOT_SEED)
VARS = ["raw", "cqr_split", "cqrr_split", "cqr_online", "cqrr_online", "cqr_aci", "cqrr_aci", "cqrr_aci_asym", "ctl"]
TSFM = ["chronos_t5_base", "chronos2", "timesfm25", "moirai2"]
A = 1 - C.NOMINAL


def add_metrics(d, v):
    lo, hi, y = d[f"{v}_lo"], d[f"{v}_hi"], d["y"]
    d[f"{v}_below"] = (y < lo).astype(float)
    d[f"{v}_above"] = (y > hi).astype(float)
    d[f"{v}_cov"] = 1.0 - d[f"{v}_below"] - d[f"{v}_above"]
    d[f"{v}_w"] = hi - lo
    d[f"{v}_is"] = (hi - lo) + (2 / A) * np.maximum(lo - y, 0) + (2 / A) * np.maximum(y - hi, 0)
    return d


def boot_ratio_ci(k, n, lv=0.90):
    k, n = np.asarray(k, float), np.asarray(n, float)
    idx = RNG.integers(0, len(k), size=(C.N_BOOT, len(k)))
    bs = k[idx].sum(1) / n[idx].sum(1)
    a = (1 - lv) / 2
    return np.quantile(bs, [a, 1 - a])


def holm(p):
    p = np.asarray(p, float)
    o, adj, cur = np.argsort(p), np.empty(len(p)), 0.0
    for r, i in enumerate(o):
        cur = max(cur, (len(p) - r) * p[i])
        adj[i] = min(1.0, cur)
    return adj


def summarize(g, v, cluster):
    """g: 채점일 행, cluster: 부트스트랩 단위 열 이름."""
    cl = g.groupby(cluster).agg(k=(f"{v}_cov", "sum"), n=(f"{v}_cov", "size"))
    lo90, hi90 = boot_ratio_ci(cl["k"], cl["n"])
    cov = g[f"{v}_cov"].mean()
    return {"variant": v, "n": len(g), "cov": cov, "err_pp": (cov - C.NOMINAL) * 100,
            "lo90_pp": (lo90 - C.NOMINAL) * 100, "hi90_pp": (hi90 - C.NOMINAL) * 100,
            "within": bool(lo90 >= C.NOMINAL - C.SUBST_COV and hi90 <= C.NOMINAL + C.SUBST_COV),  # 원고 H3: 2%p
            "below_pct": g[f"{v}_below"].mean() * 100, "above_pct": g[f"{v}_above"].mean() * 100,
            "width": g[f"{v}_w"].mean(), "is": g[f"{v}_is"].mean()}


def load_one(f):
    d = pd.read_parquet(f)
    d = d[d["scored"]].reset_index(drop=True)
    for v in VARS:
        d = add_metrics(d, v)
    return d


def load(rows_dir, ds):
    fs = sorted(glob.glob(str(rows_dir / f"*__{ds}.parquet")))
    d = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
    for v in VARS:
        d = add_metrics(d, v)
    return d


def part_a(real, syn, out):
    rs = real[real["scored"]].copy()
    rs["month"] = pd.to_datetime(rs["date"]).dt.to_period("M").astype(str)
    rows = []
    for (m, L, k), g in rs.groupby(["model", "L", "input"]):
        for v in VARS:
            r = summarize(g, v, "month")
            rows.append({"model": m, "L": L, "input": k, **r})
    ar = pd.DataFrame(rows)
    base = ar[ar.variant == "raw"].set_index(["model", "L", "input"])[["width", "is"]]
    ar = ar.join(base, on=["model", "L", "input"], rsuffix="_raw")
    ar["width_ratio"] = ar["width"] / ar["width_raw"]
    ar["is_ratio"] = ar["is"] / ar["is_raw"]
    ar.to_csv(out / "A_real.csv", index=False, encoding="utf-8-sig")

    rows = []
    for f in syn:
        ss = load_one(f)
        for (m, L, k, sc), g in ss.groupby(["model", "L", "input", "scenario"]):
            for v in VARS:
                rows.append({"model": m, "L": L, "input": k, "scenario": sc, **summarize(g, v, "unit")})
        del ss
    asy = pd.DataFrame(rows)
    base = asy[asy.variant == "raw"].set_index(["model", "L", "input", "scenario"])[["width", "is"]]
    asy = asy.join(base, on=["model", "L", "input", "scenario"], rsuffix="_raw")
    orc = asy[(asy.model == "oracle") & (asy.variant == "raw")].set_index("scenario")[["width", "is"]]
    asy = asy.join(orc, on="scenario", rsuffix="_oracle")
    for c in ["width", "is"]:
        asy[f"{c}_ratio"] = asy[c] / asy[f"{c}_raw"]
        asy[f"{c}_vs_oracle"] = asy[c] / asy[f"{c}_oracle"]
    asy.to_csv(out / "A_synth.csv", index=False, encoding="utf-8-sig")

    # 요약: 조건(모델·L·입력) × 방법, 17개 시나리오 범위
    sm = asy.groupby(["model", "L", "input", "variant"]).agg(
        within_n=("within", "sum"), err_min=("err_pp", "min"), err_max=("err_pp", "max"),
        below_min=("below_pct", "min"), below_max=("below_pct", "max"),
        above_min=("above_pct", "min"), above_max=("above_pct", "max"),
        wr_min=("width_ratio", "min"), wr_max=("width_ratio", "max"),
        wo_min=("width_vs_oracle", "min"), wo_max=("width_vs_oracle", "max"),
        is_vs_oracle_min=("is_vs_oracle", "min"), is_vs_oracle_max=("is_vs_oracle", "max")).reset_index()
    sm.to_csv(out / "A_synth_summary.csv", index=False, encoding="utf-8-sig")
    return ar, asy, sm


def part_c(real, out):
    rs = real[real["scored"]].copy()
    rs["month"] = pd.to_datetime(rs["date"]).dt.to_period("M").astype(str)
    key = ["unit", "date"]
    rows = []
    for v in ["raw", "cqrr_aci", "cqr_split", "cqrr_aci_asym"]:
        for ref, conds in [("rw", [(L, k) for L in C.CONTEXTS for k in C.INPUTS]),
                           ("garch_t", [(252, k) for k in C.INPUTS])]:
            sub = []
            for m in TSFM:
                for L, k in conds:
                    a = rs[(rs.model == m) & (rs.L == L) & (rs.input == k)].set_index(key)
                    b = rs[(rs.model == ref) & (rs.L == (L if ref == "rw" else 252))].set_index(key)
                    j = a[[f"{v}_is", "month"]].join(b[[f"{v}_is"]], rsuffix="_ref", how="inner").dropna()
                    D = (j[f"{v}_is"] - j[f"{v}_is_ref"]).groupby(j["month"]).mean()
                    sub.append({"variant": v, "ref": ref, "model": m, "L": L, "input": k, "n": len(j),
                                "months": len(D), "impr_pct": (1 - j[f"{v}_is"].sum() / j[f"{v}_is_ref"].sum()) * 100,
                                "p": float(stats.ttest_1samp(D.values, 0.0).pvalue)})
            sub = pd.DataFrame(sub)
            sub["p_holm"] = holm(sub["p"].values)
            rows.append(sub)
    c = pd.concat(rows, ignore_index=True)
    c["verdict"] = np.where(c.p_holm >= 0.05, "차이 없음", np.where(c.impr_pct > 0, "TSFM이 나음", "기준이 나음"))
    c.to_csv(out / "C_real_vs_baselines.csv", index=False, encoding="utf-8-sig")
    return c


def part_d(real, syn, states, out):
    # 실제: 종목·달 실현 변동성 5분위 (b3와 같은 정의: RW 21일 행의 y로 종목·달 표준편차)
    d = real.copy()
    d["ym"] = pd.to_datetime(d["date"]).dt.to_period("M")
    ref = d[(d.model == "rw") & (d.L == 21)]
    mv = ref.groupby(["unit", "ym"])["y"].std().rename("mvol").reset_index()
    mv["q"] = pd.qcut(mv["mvol"], 5, labels=[1, 2, 3, 4, 5])
    cut = mv.groupby("q", observed=True)["mvol"].agg(["min", "max"]).mul(100)
    d = d.merge(mv[["unit", "ym", "q"]], on=["unit", "ym"])
    d = add_metrics(d, "cont")
    rows = []
    for (m, L, k), g in d.groupby(["model", "L", "input"]):
        for scheme, mask, vs in [("평가단위", g["scored"], ["raw", "cqrr_aci", "cqrr_aci_asym"]),
                                 ("연속", g["cont_scored"].fillna(False).astype(bool), ["raw", "cont"])]:
            gg = g[mask]
            for v in vs:
                um = gg.groupby(["unit", "ym", "q"], observed=True)[f"{v}_cov"].mean().reset_index()
                q1, q5 = um[um.q == 1][f"{v}_cov"], um[um.q == 5][f"{v}_cov"]
                p = float(stats.ttest_ind(q1, q5, equal_var=False).pvalue)
                r = {"model": m, "L": L, "input": k, "scheme": scheme, "variant": v, "p_q1_vs_q5": p}
                for q in [1, 2, 3, 4, 5]:
                    gq = gg[gg.q == q]
                    r[f"cov_q{q}"] = gq[f"{v}_cov"].mean() * 100
                    r[f"below_q{q}"] = gq[f"{v}_below"].mean() * 100
                    r[f"above_q{q}"] = gq[f"{v}_above"].mean() * 100
                r["gap_q1_q5"] = r["cov_q1"] - r["cov_q5"]
                rows.append(r)
    dr = pd.DataFrame(rows)
    dr.to_csv(out / "D_real_vol_quintile.csv", index=False, encoding="utf-8-sig")
    cut.to_csv(out / "D_real_quintile_cuts.csv", encoding="utf-8-sig")

    # 합성: 국면 전환 시나리오(RF·RS)의 참 국면(0 평온, 1 격변)
    rows = []
    for f in syn:
        s = load_one(f)
        s = s[s["scenario"].str.match(r"R[FS]_")].merge(states, on=["scenario", "unit", "day"], how="inner",
                                                         validate="m:1")
        for (m, L, k, sc), g in s.groupby(["model", "L", "input", "scenario"]):
            for v in ["raw", "cqrr_aci", "cqrr_aci_asym"]:
                r = {"model": m, "L": L, "input": k, "scenario": sc, "variant": v}
                for st, name in [(0, "calm"), (1, "turb")]:
                    gs = g[g.state == st]
                    r[f"cov_{name}"] = gs[f"{v}_cov"].mean() * 100
                    r[f"below_{name}"] = gs[f"{v}_below"].mean() * 100
                    r[f"above_{name}"] = gs[f"{v}_above"].mean() * 100
                    r[f"n_{name}"] = len(gs)
                r["gap_calm_turb"] = r["cov_calm"] - r["cov_turb"]
                rows.append(r)
        del s
    ds = pd.DataFrame(rows)
    ds.to_csv(out / "D_synth_true_regime.csv", index=False, encoding="utf-8-sig")
    return dr, ds, cut


def main(work, out):
    out.mkdir(parents=True, exist_ok=True)
    rows_dir = work / "rows"
    real = load(rows_dir, "real")
    syn = sorted(glob.glob(str(rows_dir / "*__synth.parquet")))
    states = pd.read_parquet(work / "synth_regime_states.parquet")
    part_a(real, syn, out)
    part_c(real, out)
    part_d(real, syn, states, out)
    print("[저장]", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    main(a.work, a.out)
