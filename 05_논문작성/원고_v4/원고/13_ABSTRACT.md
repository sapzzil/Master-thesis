# ABSTRACT

### Prediction Intervals of Pretrained Time Series Foundation Models for Financial Returns:<br>Diagnosing Calibration Error and Adaptive Conformal Prediction

> Kim, Seungmin
> Dept. of Artificial Intelligence Convergence
> Graduate School of Applied Artificial Intelligence
> Hanyang University

Whether the prediction intervals that time series foundation models (TSFMs) produce for financial returns can be used as they are has not been tested. TSFMs are pretrained on large collections of time series and produce prediction intervals for new data without further training. To use such intervals for risk limits or position sizing, an 80% interval must contain the realized value 80% of the time. This thesis treats the gap between this coverage and 80% as calibration error, and examines its source and how to correct it.

To identify the source, we ran controlled experiments on synthetic data in which one financial feature is added at a time, and applied the same protocol to real stocks. Feature strengths in the synthetic data were set from measurements on ten U.S. and Korean large-cap stocks. Four TSFMs were evaluated on next-day log returns under four combinations of context length and input form. Hypotheses and decision rules were fixed before the experiments.

Calibration error varied more with the model and input setting than with financial features. Even on data with no financial features, coverage ranged from 75% to 88% across models and settings. Adding features up to the strongest observed level moved coverage mostly within 3 percentage points. Heavy tails, contrary to expectation, raised the coverage of 80% intervals, and one setting alone (the default sampling setting of Chronos-T5) lowered coverage to 14%.

Coverage on the ten real stocks was close to coverage on feature-free synthetic data. The two differed by 1.1 percentage points on average, and the settings that deviated strongly were already visible on synthetic data. Badly miscalibrated models and settings can therefore be screened with synthetic data before use on real data.

Distributional accuracy did not exceed a simple benchmark. In quantile loss, TSFMs were worse than a Gaussian built from historical volatility (RW) in 12 of 16 settings, and matched it only in the best settings.

Adaptive conformal prediction (ACI-CQR) restored average coverage to 80% without retraining the model. The method adjusts both interval endpoints daily according to whether recent values fell outside the interval. Average coverage returned to 80% for every model and setting on both synthetic and real data, at the cost of intervals 5–48% wider than those from the true distribution.

These results support checking settings with synthetic data and correcting intervals with conformal prediction before using TSFM prediction intervals. Because this procedure does not use the model's internal structure, it can be applied in the same way to future TSFMs.

Keywords: time series foundation model, prediction interval, calibration error, coverage, controlled synthetic experiment, conformal prediction, stock returns
