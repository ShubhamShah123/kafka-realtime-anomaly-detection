# Phase 2 - Experiment Findings

## 1. Objective

Evaluate and compare statistical and machine-learning anomaly detectors on controlled synthetic sensor readings. The final comparison uses the same chronological training and final-test datasets for every detector.

## 2. Dataset

| Dataset | Total readings | Normal | Anomalies |
|---|---:|---:|---:|
| Training | 2889 | 2763 | 126 |
| Final test | 964 | 927 | 37 |

The data is synthetic and was generated to test detector behavior under controlled temperature ranges. It should not be interpreted as real industrial telemetry.

## 3. Dataset split and evaluation methodology

- Chronological 60/20/20 split: training, validation, and final test.
- Models are fitted using training data only.
- Validation was used to select the Isolation Forest decision threshold.
- The final test set was not used for threshold selection.
- All four configurations below are evaluated on the same final-test readings.

## 4. Detector configurations

| Detector | Configuration |
|---|---|
| Original Z-score | Per-sensor expanding history; current reading included in baseline; threshold > 2.0 |
| Improved Z-score | Per-sensor previous readings only; current reading added after scoring; threshold > 2.0 |
| Isolation Forest (default) | One model per sensor; contamination=0.05; random_state=42; score < 0.000 |
| Isolation Forest (selected) | Same trained models; validation-selected threshold; score < -0.020 |

## 5. Final-test results

| Detector | TN | FP | FN | TP | Precision | Recall | F1 | Accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original Z-score | 927 | 0 | 11 | 26 | 1.0000 | 0.7027 | 0.8254 | 0.9886 |
| Improved Z-score | 927 | 0 | 11 | 26 | 1.0000 | 0.7027 | 0.8254 | 0.9886 |
| Isolation Forest (0.000) | 913 | 14 | 3 | 34 | 0.7083 | 0.9189 | 0.8000 | 0.9824 |
| Isolation Forest (-0.020) | 926 | 1 | 7 | 30 | 0.9677 | 0.8108 | 0.8824 | 0.9917 |

## 6. Visual comparison

### Precision, recall and F1

![Detector comparison](./charts/phase2_detector_comparison.png)

### Confusion matrices

![Confusion matrices](./charts/phase2_confusion_matrices.png)

## 7. Interpretation

Use the final-test results above to compare the trade-off between false alarms and missed anomalies.

- Precision measures how many predicted anomalies were actual anomalies.
- Recall measures how many actual anomalies were detected.
- F1-score balances precision and recall.
- False positives represent normal readings incorrectly flagged as anomalies.
- False negatives represent actual anomalies that were missed.

The preferred detector depends on the operational cost of false alarms versus missed anomalies. F1-score alone does not establish production suitability.

## 8. Validation threshold selection

Isolation Forest threshold -0.020 was selected on the chronological validation set. Among the tested thresholds, it achieved the highest validation F1-score:

- Validation precision: 1.0000
- Validation recall: 0.8958
- Validation F1-score: 0.9451
- Validation TN=915, FP=0, FN=5, TP=43

This threshold was frozen before evaluating the final-test period. The final-test metrics are reported separately above.

## 9. Limitations

1. The readings are synthetic, not measurements from physical industrial sensors.
2. The experiments use temperature as the detector input.
3. The Z-score threshold and Isolation Forest parameters are specific to this experiment.
4. The results do not establish performance under sensor drift, missing data, communication failures, or changing operating conditions.
5. A separate operational evaluation is required before production deployment.

## 10. Phase 2 conclusion

The final comparison provides a fair evaluation of the four detector configurations on one chronological holdout period. Use the confusion matrices and precision/recall trade-offs to decide which detector should proceed to the next phase. Do not claim real-world production readiness from this synthetic experiment.

## 11. Generated files

- `phase2_final_test_predictions.csv`
- `phase2_final_test_metrics.csv`
- `charts/phase2_detector_comparison.png`
- `charts/phase2_confusion_matrices.png`
- `PHASE2_EXPERIMENT_FINDINGS.md`
