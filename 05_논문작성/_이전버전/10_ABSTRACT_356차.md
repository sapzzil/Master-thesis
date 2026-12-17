# ABSTRACT

### Diagnosing Calibration Error in Time Series Foundation Model Prediction Intervals for Financial Returns: Causes Before and After Recalibration Using Synthetic Data With Isolated Stylized Facts

> Kim, Seungmin
> Dept. of Artificial Intelligence Convergence
> Graduate School of Applied Artificial Intelligence
> Hanyang University

A time series foundation model (TSFM) is pretrained on large collections of time series and forecasts zero-shot, without retraining. Its forecasts are quantiles of a probability distribution, from which a prediction interval, a range expected to contain the actual value with a given probability, can be formed. For use in financial risk management, actual values must fall inside an 80% interval 80% of the time; this thesis measures the deviation from 80% as the calibration error. Recent studies evaluated or recalibrated this error on real financial data, but because real data mix several financial stylized facts and have no known true distribution, they could not locate its source.

This thesis answers three questions: (1) whether actual values fall inside a TSFM's 80% prediction interval with 80% probability; (2) whether the calibration error is driven by stylized facts or by the model type and input setting, and how the effect of stylized facts differs between the average error and the error by volatility regime; and (3) whether recalibration reduces the error, how it changes the intervals, and whether the recalibrated intervals are better than simple benchmarks.

To separate the sources of the error, synthetic data were generated with one stylized fact at a time (volatility clustering, heavy tails, or regime switching) at strengths measured on real stocks. Because the true distribution is known, comparison with an oracle model built from it shows whether an error comes from the model. The same procedure was applied to ten large-cap U.S. and Korean stocks. Under 16 experimental conditions of four TSFMs, 80% prediction intervals for the next day's log return were produced and recalibrated with adaptive conformal inference. A random walk (RW) and a GARCH-t model served as benchmarks, and errors within 2 percentage points were regarded as acceptable.

Before recalibration, the average error of TSFM prediction intervals arose mainly from the model and input setting rather than from stylized facts. Even on synthetic data without stylized facts, half of the 16 experimental conditions exceeded the acceptable range, and the errors on real stocks were almost the same. Strong stylized facts mostly changed the average error little. Regime switching, however, barely changed the average error while making actual values fall inside the interval less often in high-volatility periods.

Recalibration brought the average error within the acceptable range under all conditions but did not yield better intervals. In most conditions the intervals widened, and they were no better than simple benchmarks recalibrated in the same way. The regime-wise error under regime switching remained after recalibration. Under volatility clustering, even the intervals built from the true distribution became strongly biased after recalibration, with actual values falling inside more often in high-volatility periods. This bias arises not from the model but from the recalibration method.

Therefore, TSFM prediction intervals should be recalibrated before use, checked in high-volatility periods rather than judged by the average error alone, and compared with simple models recalibrated in the same way.

Keywords: time series foundation model, prediction interval, calibration error, adaptive conformal inference, financial stylized facts, synthetic data
