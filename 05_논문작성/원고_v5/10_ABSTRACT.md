# ABSTRACT

### Diagnosing Calibration Error in Time Series Foundation Model Prediction Intervals for Financial Returns: Causes Before and After Recalibration Using Synthetic Data With Isolated Stylized Facts

> Kim, Seungmin
> Dept. of Artificial Intelligence Convergence
> Graduate School of Applied Artificial Intelligence
> Hanyang University

A time series foundation model (TSFM) is pretrained on large time series collections and forecasts zero-shot. Because it needs no training for each asset, it has begun to be used in finance, yet financial series form only a tiny share of its pretraining data. Its forecasts are distribution quantiles, which form prediction intervals expected to contain the actual value with a given probability. For use in financial risk management, actual values must fall inside an 80% interval 80% of the time; this thesis measures the deviation from 80% as the calibration error. Recent studies evaluated or recalibrated this error on real financial data but could not locate its source, since real data mix several financial stylized facts and lack a known true distribution.

This thesis answers three questions: (1) whether actual values fall inside a TSFM's 80% prediction interval with 80% probability; (2) whether the calibration error is driven by stylized facts or by the model type and input setting, and how the effect of stylized facts differs between the average error and the error by volatility regime; and (3) whether recalibration reduces the error, how it changes the intervals, and whether they outperform simple benchmarks.

To separate the sources of the error, synthetic data were generated with one stylized fact at a time (volatility clustering, heavy tails, or regime switching) at strengths measured on real stocks. Because the true distribution is known, comparison with an oracle model built from it shows whether an error comes from the model. For these synthetic data and ten large-cap U.S. and Korean stocks, next-day 80% log-return intervals were produced by four TSFMs under 16 experimental conditions of input length and form, and recalibrated with adaptive conformal inference. Benchmarks were a random walk (RW) and GARCH-t, and errors within 2 percentage points were deemed acceptable.

Before recalibration, the average error arose mainly from the model and input setting rather than from stylized facts. Even on synthetic data without stylized facts, half of the 16 experimental conditions exceeded the acceptable range, and real stocks showed almost the same errors. Strong stylized facts mostly changed the average error little. Regime switching, however, barely changed it but made actual values fall inside less often in high-volatility periods.

Recalibration brought the average error within the acceptable range under all conditions but did not yield better intervals. The intervals widened in most conditions, and none outperformed similarly recalibrated simple benchmarks. The regime-wise error under regime switching remained after recalibration. Under volatility clustering, even intervals from the true distribution became strongly biased after recalibration, covering actual values more often in high-volatility periods. This bias arises not from the model but from the recalibration method.

Therefore, TSFM prediction intervals should be recalibrated before use, checked in high-volatility periods rather than judged by the average error alone, and compared with similarly recalibrated simple models.

Keywords: time series foundation model, prediction interval, calibration error, adaptive conformal inference, financial stylized facts, synthetic data
