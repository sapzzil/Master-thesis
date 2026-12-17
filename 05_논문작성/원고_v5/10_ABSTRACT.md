# ABSTRACT

### Diagnosing Calibration Error in Time Series Foundation Model Prediction Intervals for Financial Returns: Causes Before and After Recalibration Using Synthetic Data With Isolated Stylized Facts

> Kim, Seungmin
> Dept. of Artificial Intelligence Convergence
> Graduate School of Applied Artificial Intelligence
> Hanyang University

A time series foundation model (TSFM) is pretrained on large collections of time series and forecasts zero-shot without retraining. To use the 80% prediction interval built from its quantiles in financial risk management, the actual values must fall inside it 80% of the time; this thesis evaluates the deviation from 80% as the calibration error. Recent studies have examined on real financial data whether TSFM intervals are calibrated and can be recalibrated, but because real data mix several stylized facts and have no known true distribution, the sources of the error cannot be separated.

This thesis asks why TSFM prediction intervals deviate, through three questions: whether the actual values fall inside the 80% interval with 80% probability; whether the calibration error is driven by financial stylized facts or by the model and its input setting, and how this differs between the average error and the error by volatility regime; and whether recalibration reduces the error, what it does to the intervals, and whether the result is better than a simple benchmark.

The sources of the error were separated with synthetic data containing one stylized fact at a time (volatility clustering, heavy tails, or regime switching) at strengths measured on real stocks, and the same forecasting and recalibration were applied to ten large-cap U.S. and Korean stocks. An oracle model built from the true distribution identified the share of the error that cannot be avoided with the information available at forecast time, and the same diagnosis, including the oracle model, was applied after recalibration. On real stocks, the average error was compared with that on synthetic data without stylized facts, and the effect of recalibration was evaluated. Under 16 experimental conditions of four TSFMs, 80% intervals for the next day's log return were recalibrated with adaptive conformal inference; a random walk (RW) and GARCH-t served as benchmarks, and 2 percentage points as the acceptable range.

For the first question, 8 of the 16 conditions exceeded the acceptable range on both synthetic data without stylized facts and real stocks, and distributional accuracy was not higher than that of RW. For the second, the experimental conditions accounted for more than 90% of the variation in the average error, and regime switching had a small effect on the average error but a large one by volatility regime, with fewer actual values inside the intervals in the high-volatility regime. For the third, recalibration brought the average error within the acceptable range in every case, but the interval score, which reflects both width and the distance of misses, stayed about the same or became slightly worse. The regime-wise bias under regime switching remained, recalibration created an opposite bias under volatility clustering even for intervals from the true distribution, and the result was not better than RW and GARCH-t recalibrated in the same way.

Before recalibration, the average error arises mainly from the model and its input setting rather than from financial stylized facts, and the effect of regime switching appears in the error by volatility regime; after recalibration, the regime-wise bias also arises from the recalibration method itself. In practice, TSFM prediction intervals should be recalibrated, checked by volatility regime rather than only on average, and compared with simple models recalibrated in the same way.

Keywords: time series foundation model, prediction interval, calibration error, adaptive conformal inference, financial stylized facts, synthetic data
