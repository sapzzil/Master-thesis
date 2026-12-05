# ABSTRACT

### Prediction Intervals of Pretrained Time Series Foundation Models for Financial Returns: Diagnosing Calibration Error and Adaptive Conformal Prediction

> Kim, Seungmin
> Dept. of Artificial Intelligence Convergence
> Graduate School of Applied Artificial Intelligence
> Hanyang University

A time series foundation model (TSFM) is a model pretrained on large collections of time series that forecasts zero-shot without retraining. Because a TSFM gives its forecast as quantiles of a probability distribution, it can be used to build prediction intervals such as "the value falls in this range with 80% probability." To use such an interval in financial risk management, the actual values must fall inside the 80% prediction interval on 80% of the days over a period, and this thesis evaluated the deviation of that share from 80% as the calibration error. Previous studies that applied TSFMs to financial returns mainly compared point forecast accuracy and did not examine the calibration error of prediction intervals.

This thesis aims to answer three questions. First, do the actual values fall inside the 80% prediction intervals of TSFMs with 80% probability? Second, is the calibration error driven by financial features, or by the model and its input setting? Third, does correction reduce the calibration error, and does it narrow the intervals?

To answer them, the same procedure was applied to two kinds of data. One is synthetic data containing one financial feature at a time (volatility clustering, heavy tails, or regime switching), with feature strengths set from values measured on real stocks. The other is ten large-cap stocks from the United States and Korea (2017–2026). On both, four TSFMs were combined with four input conditions that vary the input length and input form, giving 16 experimental conditions; the 80% prediction intervals for the next day's log return were evaluated and then corrected with adaptive conformal inference. As a benchmark, a normal distribution built from the mean and standard deviation of past log returns (RW) was used, and a calibration error within 2 percentage points was treated as acceptable.

For the first question, 8 of the 16 conditions had calibration errors beyond the acceptable range, both on synthetic data without financial features and on real stocks. The accuracy of the whole predictive distribution was lower than that of RW in 12 of the 16 conditions. For the second question, the calibration error varied with the model and input setting far more than with financial features, contrary to expectation. Adding the features at the strength of real stocks did not make the actual values fall inside the intervals less often, and the errors on real stocks were nearly the same as those on feature-free synthetic data, differing by 1.1 percentage points on average. For the third question, adaptive conformal inference brought the calibration error within the acceptable range in every condition on both synthetic and real data without retraining the model, but the intervals became wider in most conditions.

In these experiments, the main source of the calibration error of TSFM prediction intervals was the model and its input setting rather than financial features. TSFM prediction intervals should therefore be checked before use, and correcting them with adaptive conformal inference brings the calibration error within the acceptable range at the cost of wider intervals. Because this correction uses only the model's output and does not retrain the model, it can be applied in the same way to future TSFMs. However, the accuracy of the whole predictive distribution remained at the level of a simple benchmark.

Keywords: time series foundation model, prediction interval, calibration error, adaptive conformal inference, synthetic data, financial returns
