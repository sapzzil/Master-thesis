# -*- coding: utf-8 -*-
"""
rev_calibrate.py — 308~309차 심사 의견 대응 추가 분석 (CPU, 새 예측 없음)
=========================================================================
입력: results_v4_t5fix/raw/*.parquet (분위수 예측, 03과 같은 입력), data/synthetic_v4/*.parquet
출력: results_v4_rev/ 의 CSV·parquet (기존 결과 파일은 건드리지 않음)

보정 방법(모두 03_score_calibrate_v4.py 의 aci_cqr 와 같은 틀, 평가 단위 80일 = 준비 20일 + 채점 60일):
  raw          보정 전 [q0.1, q0.9]
  cqr_split    일반 CQR: 점수 max(lo−y, y−hi), 준비 20일 점수로 k=⌈(n+1)(1−α)⌉번째를 한 번 정해 60일 고정
  cqrr_split   CQR-r: 점수를 폭 w로 나눈 것, 조정 폭 = 점수×w, 준비 20일로 고정
  cqr_online   일반 CQR, 점수 기록은 날마다 쌓되 α 고정(γ=0)
  cqrr_online  CQR-r, 점수 기록은 날마다 쌓되 α 고정(γ=0)
  cqr_aci      일반 CQR + ACI(α 갱신)
  cqrr_aci     CQR-r + ACI  ← 본문 방법(03과 같은 결과여야 함, 대조로 확인)
  cqrr_aci_asym 위·아래를 따로: 하한 점수 (lo−y)/w, 상한 점수 (y−hi)/w, 각각 목표 10%로 ACI(α 시작 0.10, 범위 0.01~0.25)
  ctl          대조군: cqrr_aci 와 채점일 평균 폭이 같게 원래 구간을 일괄 확대(03과 같음, 사후 배율)
실제 주식은 03과 같이 종목별로 끊지 않는 연속 보정(cqrr_aci)도 함께 계산한다(국면별 분석용).
"""
import argparse
import bisect
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src_v4"))
import config_v4 as C  # noqa: E402

QCOLS = [f"q{i+1}" for i in range(9)]
A0, G, CLIP = C.ACI_ALPHA, C.ACI_GAMMA, C.ACI_CLIP
WARM = C.EP_WARM
VARIANTS = ["raw", "cqr_split", "cqrr_split", "cqr_online", "cqrr_online", "cqr_aci", "cqrr_aci",
            "cqrr_aci_asym", "ctl"]


def kth(hist, a):
    k = math.ceil((len(hist) + 1) * (1 - a))
    return hist[-1] if k > len(hist) else hist[k - 1]


def calib(lo, hi, y, norm, mode):
    """mode: 'split' | 'online' | 'aci'. 03의 aci_cqr 와 같은 순서로 계산한다."""
    n = len(y)
    cl, ch = np.full(n, np.nan), np.full(n, np.nan)
    a, hist = A0, []
    for t in range(n):
        ok = np.isfinite(lo[t]) and np.isfinite(hi[t])
        w = max(hi[t] - lo[t], 1e-12) if ok else np.nan
        if t >= WARM:
            if ok and hist:
                m = kth(hist, a) * (w if norm else 1.0)
                cl[t], ch[t] = lo[t] - m, hi[t] + m
                err = 0.0 if cl[t] <= y[t] <= ch[t] else 1.0
            else:
                err = 1.0
            if mode == "aci":
                a = min(max(a + G * (A0 - err), CLIP[0]), CLIP[1])
        if ok and (mode != "split" or t < WARM):
            s = max(lo[t] - y[t], y[t] - hi[t])
            bisect.insort(hist, s / w if norm else s)
    return cl, ch


def calib_asym(lo, hi, y):
    n = len(y)
    cl, ch = np.full(n, np.nan), np.full(n, np.nan)
    a_lo = a_hi = A0 / 2
    hl, hh = [], []
    for t in range(n):
        ok = np.isfinite(lo[t]) and np.isfinite(hi[t])
        w = max(hi[t] - lo[t], 1e-12) if ok else np.nan
        if t >= WARM:
            if ok and hl:
                cl[t] = lo[t] - kth(hl, a_lo) * w
                ch[t] = hi[t] + kth(hh, a_hi) * w
                e_lo, e_hi = float(y[t] < cl[t]), float(y[t] > ch[t])
            else:
                e_lo = e_hi = 1.0
            a_lo = min(max(a_lo + G * (A0 / 2 - e_lo), CLIP[0] / 2), CLIP[1] / 2)
            a_hi = min(max(a_hi + G * (A0 / 2 - e_hi), CLIP[0] / 2), CLIP[1] / 2)
        if ok:
            bisect.insort(hl, (lo[t] - y[t]) / w)
            bisect.insort(hh, (y[t] - hi[t]) / w)
    return cl, ch


def run_file(args):
    path, rows_dir = args
    model, cond, ds = path.stem.split("__")
    L, kind = cond[1:].split("_")
    df = pd.read_parquet(path)
    df["model"], df["L"], df["input"] = model, int(L), kind
    process(df).to_parquet(rows_dir / f"{path.stem}.parquet", index=False)
    return path.stem


def process(df):
    Q = df[QCOLS].to_numpy(float)
    fin = np.isfinite(Q).all(1)
    df["lo"], df["hi"] = np.where(fin, Q[:, 0], np.nan), np.where(fin, Q[:, 8], np.nan)
    df = df.sort_values(["scenario", "unit", "episode", "day"]).reset_index(drop=True)
    out = {v: (np.full(len(df), np.nan), np.full(len(df), np.nan)) for v in VARIANTS}
    out["raw"] = (df["lo"].to_numpy().copy(), df["hi"].to_numpy().copy())
    spec = {"cqr_split": (False, "split"), "cqrr_split": (True, "split"), "cqr_online": (False, "online"),
            "cqrr_online": (True, "online"), "cqr_aci": (False, "aci"), "cqrr_aci": (True, "aci")}
    for _, idx in df.groupby(["scenario", "unit", "episode"], sort=False).indices.items():
        lo, hi, y = df["lo"].to_numpy()[idx], df["hi"].to_numpy()[idx], df["y"].to_numpy()[idx]
        for v, (norm, mode) in spec.items():
            a, b = calib(lo, hi, y, norm, mode)
            out[v][0][idx], out[v][1][idx] = a, b
        a, b = calib_asym(lo, hi, y)
        out["cqrr_aci_asym"][0][idx], out["cqrr_aci_asym"][1][idx] = a, b
    scored = (df["in_main"] & (df["day"] > WARM)).to_numpy()
    # 대조군: 03과 같이 합성=시나리오별, 실제=전체 묶음에서 채점일 평균 폭을 맞춤
    key = "scenario" if df["dataset"].iloc[0] == "synth" else "dataset"
    clo, chi = np.full(len(df), np.nan), np.full(len(df), np.nan)
    cal_w = out["cqrr_aci"][1] - out["cqrr_aci"][0]
    raw_w = df["hi"].to_numpy() - df["lo"].to_numpy()
    for _, idx in df.groupby(key).indices.items():
        s = scored[idx] & np.isfinite(cal_w[idx]) & np.isfinite(raw_w[idx])
        ratio = cal_w[idx][s].mean() / raw_w[idx][s].mean()
        mid = (df["lo"].to_numpy()[idx] + df["hi"].to_numpy()[idx]) / 2
        half = raw_w[idx] / 2 * ratio
        clo[idx], chi[idx] = mid - half, mid + half
    out["ctl"] = (clo, chi)
    keep = df[["dataset", "scenario", "unit", "episode", "day", "date", "in_main", "y", "model", "L", "input"]].copy()
    keep["scored"] = scored
    for v in VARIANTS:
        keep[f"{v}_lo"], keep[f"{v}_hi"] = out[v]
    # 실제 주식: 연속 보정(03 보조 분석과 같음)
    if df["dataset"].iloc[0] == "real":
        keep["cont_lo"], keep["cont_hi"], keep["cont_scored"] = np.nan, np.nan, False
        for _, idx in df.groupby("unit").indices.items():
            g = df.iloc[idx].sort_values("date")
            a, b = calib(g["lo"].to_numpy(), g["hi"].to_numpy(), g["y"].to_numpy(), True, "aci")
            keep.loc[g.index, "cont_lo"], keep.loc[g.index, "cont_hi"] = a, b
            keep.loc[g.index[WARM:], "cont_scored"] = True
    return keep


def oracle_df(syn_dir):
    o = pd.read_parquet(syn_dir / "oracle_v4.parquet")
    syn = pd.read_parquet(syn_dir / "synthetic_v4.parquet")
    syn = syn[syn["t"] >= C.FIRST_TARGET].assign(day=lambda d: d["t"] - C.FIRST_TARGET + 1)
    o = o.merge(syn[["scenario", "s", "day", "r"]], on=["scenario", "s", "day"], how="inner", validate="1:1")
    df = pd.DataFrame({"dataset": "synth", "scenario": o["scenario"], "unit": o["s"].astype(str), "episode": 1,
                       "day": o["day"], "date": pd.NaT, "in_main": True, "y": o["r"]})
    for c in QCOLS:
        df[c] = o[c].to_numpy()
    df["model"], df["L"], df["input"] = "oracle", 0, "-"
    return df


def regime_states(syn_dir):
    """국면 전환(RF·RS) 시나리오의 참 국면을 생성 코드로 다시 꺼내고, 수익률이 저장값과 같은지 확인."""
    spec = importlib.util.spec_from_file_location("gen", HERE.parent / "src_v4" / "01_generate_synthetic_v4.py")
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    syn = pd.read_parquet(syn_dir / "synthetic_v4.parquet")
    rows, maxdiff = [], 0.0
    for name, axis, lv, par in C.scenarios():
        if axis not in ("RF", "RS"):
            continue
        for s in range(C.N_SERIES):
            r, _, st = gen.gen_regime(par, gen.base_draws(s))
            saved = syn[(syn["scenario"] == name) & (syn["s"] == s)].sort_values("t")["r"].to_numpy()
            maxdiff = max(maxdiff, float(np.max(np.abs(saved - r))))
            t = np.arange(C.FIRST_TARGET, C.FIRST_TARGET + C.EP_LEN)
            rows.append(pd.DataFrame({"scenario": name, "unit": str(s), "day": t - C.FIRST_TARGET + 1,
                                      "state": st[t]}))
    return pd.concat(rows, ignore_index=True), maxdiff


def main(raw_dir, syn_dir, out_dir, workers):
    rows_dir = out_dir / "rows"
    rows_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(raw_dir.glob("*.parquet"))
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(workers) as ex:
        for name in ex.map(run_file, [(f, rows_dir) for f in files]):
            print("  완료", name, flush=True)
    process(oracle_df(syn_dir)).to_parquet(rows_dir / "oracle__L0_-__synth.parquet", index=False)
    st, maxdiff = regime_states(syn_dir)
    st.to_parquet(out_dir / "synth_regime_states.parquet", index=False)
    print(f"[저장] rows {len(files) + 1}개 파일, 국면 {len(st)}행, 국면 재생성 수익률 최대 차이 {maxdiff:.2e}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, required=True)
    ap.add_argument("--syn", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    main(a.raw, a.syn, a.out, a.workers)
