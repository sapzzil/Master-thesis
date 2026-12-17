# ABSTRACT

### Diagnosing Calibration Error in Time Series Foundation Model Prediction Intervals for Financial Returns: Causes Before and After Recalibration Using Synthetic Data With Isolated Stylized Facts

> Kim, Seungmin
> Dept. of Artificial Intelligence Convergence
> Graduate School of Applied Artificial Intelligence
> Hanyang University

A time series foundation model (TSFM) is pretrained on large time series collections and forecasts zero-shot without retraining. Using its 80% prediction interval in financial risk management requires actual values to fall inside it 80% of the time; this thesis evaluates the deviation from 80% as the calibration error. Recent studies tested on real financial data whether TSFM intervals are calibrated and whether they can be recalibrated, but could not separate the sources of the error, because real data mix multiple stylized facts and lack a known true distribution.

This thesis asks why TSFM prediction intervals deviate, through three questions: whether actual values fall inside the 80% interval with 80% probability; whether the calibration error is driven by stylized facts or by the model and input setting, in the average error and the error by volatility regime; and whether recalibration reduces the error, how it alters the intervals, and whether the result outperforms simple benchmarks.

The sources of the error were separated using synthetic data containing one stylized fact at a time (volatility clustering, heavy tails, or regime switching) at strengths measured on real stocks, alongside ten large-cap U.S. and Korean stocks. On synthetic data, an oracle model built from the true distribution isolated the error unavoidable at forecast time, both before and after recalibration; on real stocks, the average error was compared with that on synthetic data without stylized facts. Across 16 conditions of four TSFMs, 80% intervals for the next day's log return were recalibrated with adaptive conformal inference, with a random walk (RW) and GARCH-t as benchmarks and 2 percentage points as the acceptable range.

First, 8 of the 16 conditions exceeded the acceptable range on both synthetic data without stylized facts and real stocks, and distributional accuracy did not exceed that of RW. Second, the experimental conditions, mainly model differences and model-by-input interactions, explained over 90% of the variation in the average error, whereas regime switching had little effect on the average error but caused large under-coverage in the high-volatility regime. Third, recalibration brought all average errors within the acceptable range, but interval scores stayed similar or slightly worsened, the regime-wise bias under regime switching persisted, recalibration induced an opposite bias under volatility clustering even for the oracle intervals, and the intervals did not outperform RW or GARCH-t recalibrated in the same way.

Before recalibration, the average error stems mainly from the model and input setting rather than from stylized facts, while regime switching surfaces in the error by volatility regime; after recalibration, the regime-wise bias also arises from the recalibration method itself. In practice, TSFM prediction intervals should be recalibrated, checked by volatility regime rather than only on average, and compared with simple models recalibrated in the same way.

Keywords: time series foundation model, prediction interval, calibration error, adaptive conformal inference, financial stylized facts, synthetic data
