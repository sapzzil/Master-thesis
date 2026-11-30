# ABSTRACT

### Prediction Intervals of Pretrained Time Series Foundation Models for Financial Returns:<br>Diagnosing Calibration Error and Adaptive Conformal Prediction

> Kim, Seungmin
> Dept. of Artificial Intelligence Convergence
> Graduate School of Applied Artificial Intelligence
> Hanyang University

A time series foundation model (TSFM) is a model pretrained on large collections of time series that forecasts new data zero-shot. A TSFM predicts the probability distribution of the next value and outputs it as quantiles, from which a prediction interval such as "the value falls in this range with 80% probability" can be built. To use such an interval for financial risk management, the realized value must fall inside the 80% interval 80% of the time. This proportion is called coverage, and the gap between coverage and 80% is called calibration error. However, previous TSFM studies in finance have mainly compared point forecast accuracy and have not examined the calibration error of prediction intervals.

This thesis aims to answer three questions. First, does the calibration error of TSFM prediction intervals grow as the features of financial data become stronger? Second, how do the coverage and accuracy of TSFM prediction intervals turn out on real stocks? Third, can this error be corrected without retraining the model?

To answer them, we ran three experiments. Experiment 1 examined the effect of financial features on the error using synthetic data in which one financial feature (volatility clustering, heavy tails, or regime switching) is added at a time. Experiment 2 applied the same procedure to ten U.S. and Korean large-cap stocks (2017-2026). Experiment 3 applied adaptive conformal prediction to both data sets to check the effect of correction. Four TSFMs were evaluated under four input conditions that vary context length and input form, and the 80% prediction intervals for next-day returns were compared across all 16 experimental conditions.

In Experiment 1, contrary to expectation, calibration error varied more with the model and input setting than with financial features. Even on data with no financial features, half of the 16 experimental conditions failed to keep the target coverage, and adding financial features at the strength of real stocks barely changed coverage. In Experiment 2, coverage on real stocks was almost the same as coverage on synthetic data without financial features. However, the accuracy of the whole predictive distribution was no better than that of a simple Gaussian built from historical volatility. In Experiment 3, adaptive conformal prediction restored average coverage to 80% in every experimental condition on both synthetic and real stock data without retraining the model, but in most conditions the intervals became wider.

Within the scope of these experiments, the main source of the calibration error of TSFM prediction intervals on financial data was the model and input setting rather than financial features. Therefore, checking the model and setting with synthetic data and correcting the intervals with conformal prediction before use keeps the coverage on target. Both methods use only the model's output and do not retrain the model, so they can be applied in the same way to future TSFMs. However, even after correction, the accuracy of the whole distribution remains at the level of a simple benchmark.

Keywords: time series foundation model, prediction interval, calibration error, coverage, synthetic data, conformal prediction, stock returns
