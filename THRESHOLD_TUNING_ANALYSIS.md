
# Isolation Forest Decision Threshold Tuning — Experiment 2

## 1. Objective

The objective of this experiment was to investigate whether adjusting the Isolation Forest decision threshold could improve anomaly detection performance.

In the previous anomaly score analysis, we observed:

- 18 false positives.
- 4 false negatives.
- False-positive anomaly scores were generally close to zero.
- Some missed anomalies also had scores close to the decision boundary.

This suggested that adjusting the classification threshold might improve the balance between precision and recall.

Instead of retraining the Isolation Forest models, we evaluated different thresholds using the anomaly scores already generated during the original evaluation.

---

## 2. Experimental Configuration

| Parameter | Value |
|---|---|
| Dataset | challenging_sensor_readings |
| Model | Isolation Forest |
| Number of models | 5 (one per sensor) |
| Feature | Temperature |
| Contamination | 0.05 |
| Random state | 42 |
| Original decision threshold | 0.000 |
| Evaluation dataset | Existing Experiment 2 test set |
| Total test readings | 1,445 |

The original Isolation Forest models and their anomaly scores remained unchanged.

Only the classification threshold was modified.

### Classification rule

The default classification rule is:

```python
predicted_anomaly = anomaly_score < 0
```

For threshold tuning, the rule becomes:

```python
predicted_anomaly = anomaly_score < threshold
```

A reading is classified as anomalous when its anomaly score is below the selected threshold.

A lower threshold makes the detector more conservative, while a higher threshold makes it more sensitive to potential anomalies.

---

## 3. Thresholds Evaluated

The following 15 thresholds were evaluated:

```text
-0.040
-0.030
-0.020
-0.015
-0.010
-0.005
 0.000
 0.005
 0.010
 0.015
 0.020
 0.030
 0.040
 0.050
 0.060
```

For each threshold, the following metrics were calculated:

- True Negatives (TN)
- False Positives (FP)
- False Negatives (FN)
- True Positives (TP)
- Precision
- Recall
- F1 Score

---

## 4. Threshold Evaluation Results

| Threshold | TN | FP | FN | TP | Precision | Recall | F1 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| -0.040 | 1380 | 0 | 23 | 42 | 1.0000 | 0.6462 | 0.7850 |
| -0.030 | 1379 | 1 | 18 | 47 | 0.9792 | 0.7231 | 0.8319 |
| -0.020 | 1376 | 4 | 14 | 51 | 0.9273 | 0.7846 | 0.8500 |
| -0.015 | 1376 | 4 | 11 | 54 | 0.9310 | 0.8308 | 0.8780 |
| **-0.010** | **1374** | **6** | **9** | **56** | **0.9032** | **0.8615** | **0.8819** |
| -0.005 | 1369 | 11 | 6 | 59 | 0.8429 | 0.9077 | 0.8741 |
| 0.000 | 1362 | 18 | 4 | 61 | 0.7722 | 0.9385 | 0.8472 |
| 0.005 | 1359 | 21 | 4 | 61 | 0.7439 | 0.9385 | 0.8299 |
| 0.010 | 1358 | 22 | 3 | 62 | 0.7381 | 0.9538 | 0.8322 |
| 0.015 | 1356 | 24 | 3 | 62 | 0.7209 | 0.9538 | 0.8212 |
| 0.020 | 1354 | 26 | 3 | 62 | 0.7045 | 0.9538 | 0.8105 |
| 0.030 | 1344 | 36 | 2 | 63 | 0.6364 | 0.9692 | 0.7683 |
| 0.040 | 1337 | 43 | 1 | 64 | 0.5981 | 0.9846 | 0.7442 |
| 0.050 | 1322 | 58 | 1 | 64 | 0.5246 | 0.9846 | 0.6845 |
| 0.060 | 1287 | 93 | 1 | 64 | 0.4076 | 0.9846 | 0.5766 |

---

## 5. Best Threshold Identified

<badge color="success">Best F1 among tested thresholds</badge>

The threshold `-0.010` achieved the highest F1 score among the 15 evaluated thresholds.

### Best threshold results

| Metric | Result |
|---|---:|
| Selected threshold | -0.010 |
| True Negatives | 1,374 |
| False Positives | 6 |
| False Negatives | 9 |
| True Positives | 56 |
| Precision | 0.9032 |
| Recall | 0.8615 |
| F1 Score | **0.8819** |

The detector achieved:

- 90.32% precision.
- 86.15% recall.
- 0.8819 F1 score.

This represents a better balance between precision and recall than the original threshold.

---

## 6. Default vs Tuned Threshold Comparison

The most important comparison is between the original threshold (`0.000`) and the best tested threshold (`-0.010`).

| Metric | Default (0.000) | Tuned (-0.010) |
|---|---:|---:|
| TN | 1,362 | 1,374 |
| FP | 18 | 6 |
| FN | 4 | 9 |
| TP | 61 | 56 |
| Precision | 0.7722 | 0.9032 |
| Recall | 0.9385 | 0.8615 |
| F1 Score | 0.8472 | **0.8819** |

### 6.1 False Positive Reduction

False positives decreased from 18 to 6.

This represents a reduction of:

```text
(18 - 6) / 18 × 100 = 66.67%
```

The tuned threshold reduced false alarms by approximately 66.67%.

### 6.2 Precision Improvement

Precision improved from 0.7722 to 0.9032.

This means a larger proportion of the readings flagged as anomalies were actual anomalies.

### 6.3 Recall Reduction

Recall decreased from 0.9385 to 0.8615.

The detector now misses 9 anomalies instead of 4.

This is the trade-off associated with reducing false positives.

### 6.4 F1 Score Improvement

F1 increased from 0.8472 to 0.8819.

The relative improvement is approximately 4.1%.

This indicates a better balance between precision and recall on the evaluated test dataset.

---

## 7. Interpretation of Threshold Changes

The threshold directly affects how aggressively the detector identifies anomalies.

### Lower thresholds

For example, at `-0.040`:

- False positives: 0
- True positives: 42
- False negatives: 23
- Precision: 1.0000
- Recall: 0.6462

The detector becomes highly conservative. It avoids false alarms but misses many actual anomalies.

### Higher thresholds

For example, at `0.040`:

- False positives: 43
- True positives: 64
- False negatives: 1
- Precision: 0.5981
- Recall: 0.9846

The detector identifies nearly all anomalies but generates substantially more false alarms.

### Balanced threshold

At `-0.010`:

- False positives: 6
- True positives: 56
- False negatives: 9
- Precision: 0.9032
- Recall: 0.8615
- F1: 0.8819

Among the tested thresholds, this produced the highest F1 score.

---

## 8. Important Findings

### Finding 1: Threshold adjustment significantly reduced false positives

Moving the threshold from `0.000` to `-0.010` reduced false positives from 18 to 6.

This demonstrates that some of the original false alarms were sensitive to the decision boundary.

### Finding 2: Higher precision comes at the cost of recall

The tuned threshold improved precision but reduced recall.

The detector now misses five additional anomalies compared with the original configuration.

### Finding 3: The best threshold depends on application requirements

For industrial monitoring, missing a genuine equipment anomaly may be more costly than generating a false alarm.

Therefore, the threshold should not be selected solely based on F1 score.

The operational cost of false positives and false negatives must also be considered.

### Finding 4: Threshold tuning does not retrain the model

The Isolation Forest models, training data, and anomaly scores remained unchanged.

Only the decision boundary was modified.

This makes the experiment useful for understanding the effect of classification thresholds independently of model retraining.

---

## 9. Important Evaluation Limitation

**The threshold was selected using the existing test dataset.**

This introduces test-set selection bias because the same dataset was used both to select the threshold and evaluate its performance.

Therefore, the F1 score of 0.8819 should be treated as an exploratory result, not as final unbiased performance.

A separate chronological validation dataset is needed to select the threshold.

The selected threshold should then be evaluated on an untouched chronological test dataset.

This will provide a more reliable estimate of how the detector performs on unseen readings.

---

## 10. Next Steps

The next experiment will focus on validating the threshold.

Planned workflow:

1. Create a chronological training, validation, and test split.
2. Train the five Isolation Forest models using only the training portion.
3. Evaluate candidate thresholds using the validation portion.
4. Select a threshold based on the desired precision-recall trade-off.
5. Evaluate the selected threshold on the untouched test portion.
6. Compare the validated Isolation Forest results against the original and improved Z-score detectors.

The existing Experiment 2 results and prediction files will be preserved.

---

## 11. Conclusion

Threshold tuning improved the exploratory Isolation Forest results.

The default threshold of `0.000` produced an F1 score of 0.8472, while the threshold of `-0.010` achieved 0.8819.

The tuned threshold reduced false positives from 18 to 6, improving precision from 77.22% to 90.32%.

However, recall decreased from 93.85% to 86.15%, increasing missed anomalies from 4 to 9.

The results demonstrate that decision threshold selection has a significant effect on anomaly detection performance.

The threshold `-0.010` is retained as a candidate for further validation, but it will not be treated as the final production threshold until evaluated on unseen chronological data.
