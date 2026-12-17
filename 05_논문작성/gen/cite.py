# -*- coding: utf-8 -*-
"""원고_v5의 [@key] 인용을 첫 등장 순서 번호 [n]으로 바꾸어 원고_v5/_build/에 쓰고, 참고문헌 목록(09_참고문헌.md)을 만든다.
원본 md에는 [@key]를 그대로 둔다(인용이 바뀌어도 번호가 자동으로 다시 매겨지게).
사용: python3 gen/cite.py
"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent / "원고_v5"
BUILD = ROOT / "_build"
CHAPTERS = ["02_제1장_서론.md", "03_제2장_이론적배경.md", "04_제3장_연구설계.md", "05_제4장_캘리브레이션_평가.md",
            "06_제5장_요인분석.md", "07_제6장_사후보정.md", "08_제7장_결론.md"]
REFS = {
 "ansari2024": "A. F. Ansari, L. Stella, C. Turkmen, X. Zhang, P. Mercado, H. Shen, et al., \"Chronos: Learning the language of time series,\" Transactions on Machine Learning Research, 2024. arXiv:2403.07815.",
 "ansari2025": "A. F. Ansari, O. Shchur, J. Küken, A. Auer, B. Han, P. Mercado, et al., \"Chronos-2: From univariate to universal forecasting,\" arXiv:2510.15821, 2025.",
 "das2024": "A. Das, W. Kong, R. Sen, and Y. Zhou, \"A decoder-only foundation model for time-series forecasting,\" in Proc. 41st Int. Conf. Machine Learning (ICML), 2024. arXiv:2310.10688.",
 "woo2024": "G. Woo, C. Liu, A. Kumar, C. Xiong, S. Savarese, and D. Sahoo, \"Unified training of universal time series forecasting transformers,\" in Proc. 41st Int. Conf. Machine Learning (ICML), 2024. arXiv:2402.02592.",
 "liu2025": "C. Liu, T. Aksu, J. Liu, X. Liu, H. Yan, Q. Pham, et al., \"Moirai 2.0: When less is more for time series forecasting,\" arXiv:2511.11698, 2025.",
 "rahimikia2025": "E. Rahimikia, H. Ni, and W. Wang, \"Re(Visiting) time series foundation models in finance,\" arXiv:2511.18578, 2025.",
 "noguer2026": "M. Noguer i Alonso and R. P. Franklin, \"Pretrained time-series foundation models for financial return forecasting,\" arXiv:2606.27100, 2026.",
 "basel1996": "Basel Committee on Banking Supervision, Supervisory framework for the use of \"backtesting\" in conjunction with the internal models approach to market risk capital requirements. Bank for International Settlements, 1996.",
 "michael2026": "P. Michael, M. Symeonides, and D. Trihinas, \"Evaluating accuracy and probabilistic reliability of zero-shot time series foundation models,\" arXiv:2609.25788, 2026.",
 "sun2026": "J. Sun, K. J. L. Koa, R. Ni, Y. Liu, H. Chen, and K.-W. Huang, \"FinStressTS: A parametric synthetic benchmark for time-series forecasting in finance,\" in Proc. 32nd ACM SIGKDD Conf. Knowledge Discovery and Data Mining (KDD), 2026. arXiv:2606.03184.",
 "romano2019": "Y. Romano, E. Patterson, and E. Candès, \"Conformalized quantile regression,\" in Advances in Neural Information Processing Systems, vol. 32, 2019.",
 "gibbs2021": "I. Gibbs and E. Candès, \"Adaptive conformal inference under distribution shift,\" in Advances in Neural Information Processing Systems, vol. 34, 2021.",
 "cont2001": "R. Cont, \"Empirical properties of asset returns: Stylized facts and statistical issues,\" Quantitative Finance, vol. 1, no. 2, pp. 223–236, 2001.",
 "engle1982": "R. F. Engle, \"Autoregressive conditional heteroscedasticity with estimates of the variance of United Kingdom inflation,\" Econometrica, vol. 50, no. 4, pp. 987–1007, 1982.",
 "bollerslev1986": "T. Bollerslev, \"Generalized autoregressive conditional heteroskedasticity,\" Journal of Econometrics, vol. 31, no. 3, pp. 307–327, 1986.",
 "bollerslev1987": "T. Bollerslev, \"A conditionally heteroskedastic time series model for speculative prices and rates of return,\" The Review of Economics and Statistics, vol. 69, no. 3, pp. 542–547, 1987.",
 "hamilton1989": "J. D. Hamilton, \"A new approach to the economic analysis of nonstationary time series and the business cycle,\" Econometrica, vol. 57, no. 2, pp. 357–384, 1989.",
 "gneiting2007": "T. Gneiting, F. Balabdaoui, and A. E. Raftery, \"Probabilistic forecasts, calibration and sharpness,\" Journal of the Royal Statistical Society: Series B, vol. 69, no. 2, pp. 243–268, 2007.",
 "gneiting2007b": "T. Gneiting and A. E. Raftery, \"Strictly proper scoring rules, prediction, and estimation,\" Journal of the American Statistical Association, vol. 102, no. 477, pp. 359–378, 2007.",
 "sesia2020": "M. Sesia and E. J. Candès, \"A comparison of some conformal quantile regression methods,\" Stat, vol. 9, no. 1, e261, 2020.",
 "ding2025": "X. Ding, A. Mittal, and A. Gopal, \"DELPHYNE: A pre-trained model for general and financial time series,\" arXiv preprint arXiv:2506.06288, 2025.",
 "jheng2026": "S.-L. Jheng, R. Tak, Ș. Găman, M. Mazurencu-Marinescu-Pele, and D. T. Pele, \"Can foundation models manage risk? Zero-shot VaR and ES forecasting with conformal calibration in CEE markets,\" Economic Computation and Economic Cybernetics Studies and Research, vol. 60, no. 2, pp. 267–290, 2026.",
 "chitransh2026": "Y. Chitransh, \"Regime-conditional miscalibration of Chronos-2 in Indian equity forecasting: A calibration audit with conformal correction,\" SSRN working paper, 2026.",
 "almashumah2026": "F. Al-Mashumah and Y. Dani, \"Conformal prediction intervals for daily equity returns under volatility regimes,\" Jurnal Buana Informatika, vol. 17, no. 2, pp. 127–146, 2026.",
 "koenker1978":"R. Koenker and G. Bassett, \"Regression quantiles,\" Econometrica, vol. 46, no. 1, pp. 33–50, 1978.",
 "adler2026": "C. Adler, Y. Chang, S. Abdi, F. Draxler, and P. Smyth, \"Beyond accuracy: Are time series foundation models well-calibrated?,\" in Proc. Int. Conf. Learning Representations (ICLR), 2026. arXiv:2510.16060.",
 "decker2026": "T. Decker and V. Tresp, \"Evaluating uncertainty calibration in probabilistic time series foundation models,\" in Advances in Neural Information Processing Systems, 2026. arXiv:2611.03592.",
 "vovk2005": "V. Vovk, A. Gammerman, and G. Shafer, Algorithmic learning in a random world. Springer, 2005.",
 "wilcoxon1945": "F. Wilcoxon, \"Individual comparisons by ranking methods,\" Biometrics Bulletin, vol. 1, no. 6, pp. 80–83, 1945.",
 "friedman1937": "M. Friedman, \"The use of ranks to avoid the assumption of normality implicit in the analysis of variance,\" Journal of the American Statistical Association, vol. 32, no. 200, pp. 675–701, 1937.",
 "holm1979": "S. Holm, \"A simple sequentially rejective multiple test procedure,\" Scandinavian Journal of Statistics, vol. 6, no. 2, pp. 65–70, 1979.",
 "schuirmann1987": "D. J. Schuirmann, \"A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability,\" Journal of Pharmacokinetics and Biopharmaceutics, vol. 15, no. 6, pp. 657–680, 1987.",
 "efron1979": "B. Efron, \"Bootstrap methods: Another look at the jackknife,\" The Annals of Statistics, vol. 7, no. 1, pp. 1–26, 1979.",
 "lakens2017": "D. Lakens, \"Equivalence tests: A practical primer for t tests, correlations, and meta-analyses,\" Social Psychological and Personality Science, vol. 8, no. 4, pp. 355–362, 2017.",
 "hwang2006": "S. Hwang and P. L. Valls Pereira, \"Small sample properties of GARCH estimates and persistence,\" The European Journal of Finance, vol. 12, no. 6–7, pp. 473–494, 2006.",
}
PAT = re.compile(r"\[(@[\w]+(?:;\s*@[\w]+)*)\]")

def run():
    order = []
    texts = {f: (ROOT / f).read_text(encoding="utf-8") for f in CHAPTERS}
    for f in CHAPTERS:
        for m in PAT.finditer(texts[f]):
            for k in re.findall(r"@(\w+)", m.group(1)):
                if k not in REFS: raise SystemExit(f"참고문헌에 없는 키: {k} ({f})")
                if k not in order: order.append(k)
    num = {k: i + 1 for i, k in enumerate(order)}
    BUILD.mkdir(exist_ok=True)
    def rep(m):
        ns = sorted(num[k] for k in re.findall(r"@(\w+)", m.group(1)))
        return "[" + ", ".join(map(str, ns)) + "]"
    for f in CHAPTERS:
        (BUILD / f).write_text(PAT.sub(rep, texts[f]), encoding="utf-8")
    refs = ["# 참고문헌", ""] + [f"[{num[k]}] {REFS[k]}\n" for k in order]
    (BUILD / "09_참고문헌.md").write_text("\n".join(refs), encoding="utf-8")
    unused = [k for k in REFS if k not in num]
    return len(order), unused

if __name__ == "__main__":
    n, unused = run()
    print(f"인용 {n}개, 목록에만 있고 인용 안 된 것: {unused}")
