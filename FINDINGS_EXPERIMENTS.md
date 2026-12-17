
# Anomaly Detection Evaluation — Experimental Findings

## 1. Project Overview

The objective of these experiments is to evaluate different anomaly detection algorithms for a simulated real-time sensor monitoring pipeline.

The project currently uses five simulated temperature sensors that continuously generate temperature readings.

The readings are evaluated using three anomaly detection approaches:

1. Original Z-score
2. Improved Z-score
3. Isolation Forest

The experiments are designed to understand how these algorithms behave under different anomaly conditions.

Instead of relying only on accuracy, we evaluate the detectors using:

- True Positives (TP)
- True Negatives (TN)
- False Positives (FP)
- False Negatives (FN)
- Precision
- Recall
- F1 Score

The evaluation is performed offline using CSV datasets before integrating the selected detector into the Kafka-based real-time pipeline.

---

# 2. Experimental Setup

## 2.1 Environment

| Component | Technology |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas / CSV |
| Machine Learning | Scikit-learn |
| Anomaly Detection | Z-score, Isolation Forest |
| Visualization | Matplotlib |
| Message Streaming | Apache Kafka (planned integration) |
| Database | PostgreSQL |
| Backend | FastAPI |
| Frontend | React |

Kafka integration is not part of the current offline evaluation.

The purpose of this phase is to select and understand the behavior of the anomaly detection algorithms before introducing streaming complexity.

## 2.2 Sensor Configuration

The evaluation dataset contains readings from five simulated temperature sensors.

| Sensor |
|---|
| sensor-1 |
| sensor-2 |
| sensor-3 |
| sensor-4 |
| sensor-5 |

Each reading contains information such as:

- Reading ID
- Sensor ID
- Event timestamp
- Temperature
- Actual anomaly label

The actual anomaly label is used only for offline evaluation.

It is not provided to the anomaly detection algorithms as an input feature.

---

# 3. Evaluation Methodology

## 3.1 Chronological Train-Test Split

The datasets were divided chronologically using a 70/30 split.

| Dataset | Readings |
|---|---:|
| Training | 3,371 |
| Testing | 1,445 |
| Total | 4,816 |

The first 70% of readings were used for training or establishing the detector's historical baseline.

The remaining 30% were used for evaluation.

### Why chronological splitting?

In a real-time monitoring system, a detector receives historical readings before processing future readings.

A chronological split better represents this scenario than randomly distributing observations between training and testing.

It also prevents future readings from being used to establish the historical baseline for earlier test readings.

### Split boundaries

| Dataset | First Reading | Last Reading |
|---|---|---|
| Training | 2026-10-29 04:34:24.085398 | 2026-10-29 05:30:37.627093 |
| Testing | 2026-10-29 05:30:38.627758 | 2026-10-29 06:49:37.970734 |

The training and testing periods do not overlap.

The same chronological split positions were used for both experiments.

---

# 4. Evaluation Metrics

The following metrics are used to compare detector performance.

## 4.1 Confusion Matrix

| | Actual Normal | Actual Anomaly |
|---|---|---|
| Predicted Normal | True Negative (TN) | False Negative (FN) |
| Predicted Anomaly | False Positive (FP) | True Positive (TP) |

### True Positive (TP)

An actual anomaly correctly classified as an anomaly.

### True Negative (TN)

An actual normal reading correctly classified as normal.

### False Positive (FP)

An actual normal reading incorrectly classified as an anomaly.

This creates a false alarm.

### False Negative (FN)

An actual anomaly incorrectly classified as normal.

This means the detector missed an anomaly.

## 4.2 Precision

Precision measures how many readings classified as anomalies were actually anomalies.

Precision = TP / (TP + FP)

Higher precision means fewer false alarms relative to the number of anomaly alerts.

## 4.3 Recall

Recall measures how many actual anomalies were successfully detected.

Recall = TP / (TP + FN)

Higher recall means fewer missed anomalies.

## 4.4 F1 Score

F1 score is the harmonic mean of precision and recall.

F1 = 2 × (Precision × Recall) / (Precision + Recall)

It provides a combined measure of precision and recall.

---

# 5. Experiment 1 — Baseline Dataset

## 5.1 Objective

The first experiment established baseline performance for the three anomaly detection algorithms.

The initial dataset contained clearly separated normal and anomalous temperature readings.

The purpose was to verify that the evaluation scripts, prediction logic, and metric calculations were functioning correctly.

## 5.2 Dataset Characteristics

Dataset:

`sensor_readings_evaluation.csv`

| Metric | Value |
|---|---:|
| Total readings | 4,816 |
| Normal readings | 4,599 |
| Anomalous readings | 217 |
| Anomaly percentage | 4.51% |
| Number of sensors | 5 |

### Readings by Sensor

| Sensor | Total Readings | Anomalies |
|---|---:|---:|
| sensor-1 | 987 | 47 |
| sensor-2 | 992 | 52 |
| sensor-3 | 977 | 37 |
| sensor-4 | 945 | 41 |
| sensor-5 | 915 | 40 |
| **Total** | **4,816** | **217** |

No duplicate `(sensor_id, event_time)` combinations were found.

## 5.3 Dataset Split

| Dataset | Total | Normal | Anomalies |
|---|---:|---:|---:|
| Training | 3,371 | 3,224 | 147 |
| Testing | 1,445 | 1,375 | 70 |
| **Total** | **4,816** | **4,599** | **217** |

## 5.4 Original Z-score

The original Z-score detector evaluates the current reading using a historical baseline that includes the current reading itself.

The implementation uses:

- Per-sensor historical statistics
- Population standard deviation
- Threshold = 2.0
- Standard deviation fallback = 0.01
- Warm-up period for initial readings

The detector classifies a reading as anomalous when its absolute Z-score exceeds the configured threshold.

### Evaluation Results

| Metric | Result |
|---|---:|
| True Negatives | 1,375 |
| False Positives | 0 |
| False Negatives | 0 |
| True Positives | 70 |
| Precision | 1.0000 |
| Recall | 1.0000 |
| F1 Score | 1.0000 |

## 5.5 Improved Z-score

The improved implementation evaluates the current reading using only previous readings.

The current observation is added to the historical baseline after its anomaly score has been calculated.

This prevents the current reading from influencing the statistics used to evaluate itself.

### Evaluation Results

| Metric | Result |
|---|---:|
| True Negatives | 1,375 |
| False Positives | 0 |
| False Negatives | 0 |
| True Positives | 70 |
| Precision | 1.0000 |
| Recall | 1.0000 |
| F1 Score | 1.0000 |

## 5.6 Isolation Forest

Isolation Forest was implemented using one model per sensor.

Configuration:

| Parameter | Value |
|---|---|
| Number of models | 5 |
| Features | Temperature |
| Contamination | 0.05 |
| Random state | 42 |

Each sensor has an independently trained Isolation Forest model.

The model is trained using the training temperature readings.

The ground-truth anomaly labels are not used as model input.

### Evaluation Results

| Metric | Result |
|---|---:|
| True Negatives | 1,361 |
| False Positives | 14 |
| False Negatives | 0 |
| True Positives | 70 |
| Precision | 0.8333 |
| Recall | 1.0000 |
| F1 Score | 0.9091 |

The per-sensor model selection was corrected before accepting these results. Each test reading is evaluated using the model belonging to its own sensor.

## 5.7 Experiment 1 Comparison

| Detector | TN | FP | FN | TP | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original Z-score | 1,375 | 0 | 0 | 70 | 1.0000 | 1.0000 | 1.0000 |
| Improved Z-score | 1,375 | 0 | 0 | 70 | 1.0000 | 1.0000 | 1.0000 |
| Isolation Forest | 1,361 | 14 | 0 | 70 | 0.8333 | 1.0000 | 0.9091 |

## 5.8 Experiment 1 Observations

Both Z-score detectors achieved perfect evaluation metrics.

However, this result should not be interpreted as evidence that the detectors are ready for real industrial deployment.

The initial dataset had clearly separated normal and anomalous temperature ranges.

This made the anomaly detection task relatively easy.

Isolation Forest also detected all 70 test anomalies but generated 14 false positives.

### Conclusion

Experiment 1 established that the three evaluation pipelines were functioning and provided a baseline for further testing.

A more challenging dataset was required to understand how the detectors behave when anomalies are closer to normal operating conditions.

---

# 6. Experiment 2 — Challenging Dataset

## 6.1 Objective

The second experiment introduced more moderate temperature anomalies to make the detection problem more challenging.

The goal was to evaluate whether the detectors could identify anomalies that were closer to the normal operating range.

This experiment was designed to expose differences in detector behavior that were not apparent in Experiment 1.

## 6.2 Dataset Generation

Dataset:

`challenging_sensor_readings.csv`

The dataset was generated using the original timestamps and sensor IDs, but with newly generated temperature values and ground-truth labels.

The generation process used:

- Random seed = 42
- Five simulated sensors
- 4,816 readings
- Normal temperature range = 20–30°C
- Anomaly temperature range = 30–40°C
- Anomaly probability = 5%

The dataset is synthetic. It does not represent new physical measurements from actual industrial sensors.

### Dataset Characteristics

| Metric | Value |
|---|---:|
| Total readings | 4,816 |
| Normal readings | 4,605 |
| Anomalies | 211 |
| Anomaly percentage | 4.38% |
| Number of sensors | 5 |

### Readings by Sensor

| Sensor | Anomalies |
|---|---:|
| sensor-1 | 45 |
| sensor-2 | 40 |
| sensor-3 | 45 |
| sensor-4 | 36 |
| sensor-5 | 45 |
| **Total** | **211** |

## 6.3 Dataset Split

The same chronological 70/30 split was used.

| Dataset | Total | Normal | Anomalies |
|---|---:|---:|---:|
| Training | 3,371 | 3,225 | 146 |
| Testing | 1,445 | 1,380 | 65 |
| **Total** | **4,816** | **4,605** | **211** |

### Split Details

| Metric | Training | Testing |
|---|---|---|
| First timestamp | 04:34:24.085398 | 05:30:38.627758 |
| Last timestamp | 05:30:37.627093 | 06:49:37.970734 |
| Total readings | 3,371 | 1,445 |
| Normal readings | 3,225 | 1,380 |
| Anomalies | 146 | 65 |

There was no chronological overlap between the training and testing periods.

## 6.4 Important Dataset Limitation

Although the second dataset introduced moderate anomalies, the normal and anomalous temperature ranges only touch at 30°C.

- Normal: 20–30°C
- Anomalies: 30–40°C

These distributions do not substantially overlap.

Therefore, Experiment 2 represents a moderate-deviation test rather than a fully overlapping-distribution anomaly detection problem.

A future experiment should introduce genuine overlap between normal and anomalous temperature distributions.

---

# 7. Experiment 2 — Detector Evaluation

## 7.1 Original Z-score

The original Z-score detector calculates the current reading's deviation using a historical baseline that includes the current reading.

Configuration:

| Parameter | Value |
|---|---|
| Evaluation threshold | 2.0 |
| Baseline | Historical readings including current reading |
| Statistics | Mean and population standard deviation |
| Standard deviation fallback | 0.01 |
| Processing | Per sensor |

### Evaluation Results

| Metric | Result |
|---|---:|
| True Negatives | 1,380 |
| False Positives | 0 |
| False Negatives | 22 |
| True Positives | 43 |
| Precision | 1.0000 |
| Recall | 0.6615 |
| F1 Score | 0.7963 |

### Interpretation

The original Z-score detector did not generate any false positives.

However, it detected only 43 of the 65 actual anomalies.

It missed 22 anomalies.

This indicates that the detector was conservative when identifying moderate deviations from normal temperatures.

---

## 7.2 Improved Z-score

The improved Z-score detector evaluates the current reading using only previous observations.

The current reading is added to the historical baseline after anomaly evaluation.

This approach better represents a streaming environment in which the detector should not use the observation being evaluated to calculate its own baseline.

### Evaluation Results

| Metric | Result |
|---|---:|
| True Negatives | 1,380 |
| False Positives | 0 |
| False Negatives | 22 |
| True Positives | 43 |
| Precision | 1.0000 |
| Recall | 0.6615 |
| F1 Score | 0.7963 |

### Interpretation

The improved implementation produced exactly the same confusion matrix as the original implementation.

This does not mean the two implementations are identical.

They use different baseline update orders, but the difference did not change the classification results for this particular dataset and configuration.

The improved approach still missed 22 anomalies.

---

## 7.3 Isolation Forest

Isolation Forest was trained independently for each sensor.

Configuration:

| Parameter | Value |
|---|---|
| Number of models | 5 |
| Features | Temperature |
| Contamination | 0.05 |
| Random state | 42 |
| Training data | Training temperature readings |
| Evaluation data | Testing temperature readings |

The model uses the statistical distribution of the training observations to identify unusual readings.

### Evaluation Results

| Metric | Result |
|---|---:|
| True Negatives | 1,362 |
| False Positives | 18 |
| False Negatives | 4 |
| True Positives | 61 |
| Precision | 0.7722 |
| Recall | 0.9385 |
| F1 Score | 0.8472 |

### Interpretation

Isolation Forest detected 61 out of 65 actual anomalies.

It missed only 4 anomalies.

However, it also incorrectly classified 18 normal readings as anomalies.

Compared with the Z-score detectors, Isolation Forest achieved:

- Higher recall
- Higher F1 score
- Lower precision
- More false positives

---

# 8. Experiment 2 — Overall Comparison

The following table summarizes the performance of all three detectors.

| Detector | TN | FP | FN | TP | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original Z-score | 1,380 | 0 | 22 | 43 | 1.0000 | 0.6615 | 0.7963 |
| Improved Z-score | 1,380 | 0 | 22 | 43 | 1.0000 | 0.6615 | 0.7963 |
| Isolation Forest | 1,362 | 18 | 4 | 61 | 0.7722 | 0.9385 | 0.8472 |

## 8.1 Precision Comparison

Both Z-score detectors achieved 100% precision.

This means every anomaly predicted by either detector was an actual anomaly in this test set.

Isolation Forest achieved 77.22% precision.

This indicates that a larger proportion of its anomaly predictions were false alarms.

## 8.2 Recall Comparison

Isolation Forest achieved the highest recall at 93.85%.

It detected 61 of the 65 actual anomalies.

Both Z-score detectors achieved 66.15% recall.

They detected 43 of the 65 actual anomalies.

## 8.3 F1 Score Comparison

Isolation Forest achieved the highest F1 score at 0.8472.

The two Z-score implementations achieved 0.7963.

This indicates that Isolation Forest provided the best balance of precision and recall among the three detectors in this experiment.

However, the best detector ultimately depends on the application's tolerance for false alarms and missed anomalies.

---

# 9. False Negative Analysis

## 9.1 Objective

After evaluating Experiment 2, we investigated the anomalies that were incorrectly classified as normal.

A false negative occurs when:

- Actual label = Anomaly
- Predicted label = Normal

These readings represent anomalies that the detector failed to identify.

## 9.2 False Negative Summary

| Detector | False Negatives |
|---|---:|
| Original Z-score | 22 |
| Improved Z-score | 22 |
| Isolation Forest | 4 |

The two Z-score implementations missed the same 22 anomalies.

Isolation Forest missed only 4 anomalies.

## 9.3 Overlap Between Missed Anomalies

The comparison of missed readings produced the following findings:

- Original Z-score and Improved Z-score shared all 22 missed anomalies.
- Original Z-score and Isolation Forest shared 4 missed anomalies.
- All three detectors shared 4 missed anomalies.

This means Isolation Forest successfully detected 18 anomalies that both Z-score implementations missed.

## 9.4 Four Anomalies Missed by All Detectors

| Reading ID | Sensor ID | Temperature (°C) |
|---:|---|---:|
| 3964 | sensor-1 | 30.30 |
| 4129 | sensor-5 | 31.01 |
| 4336 | sensor-3 | 30.62 |
| 5002 | sensor-4 | 30.10 |

These four readings were classified as normal by all three detectors despite having actual anomaly labels.

Their temperatures were close to the upper boundary of the normal range.

## 9.5 Z-score Missed Anomalies

The Z-score detectors missed the following 22 readings:

| Reading ID | Sensor ID | Temperature (°C) |
|---:|---|---:|
| 3621 | sensor-2 | 31.12 |
| 3665 | sensor-2 | 30.18 |
| 3682 | sensor-1 | 31.05 |
| 3701 | sensor-2 | 31.46 |
| 3766 | sensor-3 | 31.53 |
| 3811 | sensor-2 | 30.59 |
| 3896 | sensor-2 | 31.95 |
| 3953 | sensor-3 | 32.19 |
| 3954 | sensor-3 | 32.23 |
| 3961 | sensor-3 | 31.15 |
| 3964 | sensor-1 | 30.30 |
| 4122 | sensor-4 | 31.15 |
| 4129 | sensor-5 | 31.01 |
| 4257 | sensor-2 | 30.70 |
| 4336 | sensor-3 | 30.62 |
| 4539 | sensor-5 | 31.56 |
| 4566 | sensor-2 | 30.41 |
| 4587 | sensor-2 | 31.92 |
| 4753 | sensor-5 | 32.69 |
| 4966 | sensor-4 | 31.80 |
| 5002 | sensor-4 | 30.10 |
| 5028 | sensor-2 | 32.16 |

### Observations

All 22 missed anomaly temperatures were between 30.10°C and 32.69°C.

These readings were relatively close to the upper boundary of the normal temperature range.

This indicates that the Z-score detectors struggled to identify some moderate temperature deviations.

The historical mean and standard deviation influence the calculated Z-score.

A moderate deviation may not exceed the configured threshold of 2.0.

### Important finding

Both Z-score implementations missed exactly the same anomalies.

Changing the baseline update order alone did not improve recall on this dataset.

---

# 10. False Positive Analysis

## 10.1 Objective

After investigating false negatives, we analyzed the false positives generated by each detector.

The objective was to understand which normal readings were incorrectly classified as anomalies.

## 10.2 False Positive Summary

| Detector | False Positives |
|---|---:|
| Original Z-score | 0 |
| Improved Z-score | 0 |
| Isolation Forest | 18 |

Only Isolation Forest generated false positives.

## 10.3 False Positives by Sensor

| Sensor | False Positives |
|---|---:|
| sensor-1 | 3 |
| sensor-2 | 7 |
| sensor-3 | 1 |
| sensor-4 | 3 |
| sensor-5 | 4 |
| **Total** | **18** |

Sensor-2 contributed the highest number of false positives.

However, further analysis is required to compare false-positive rates relative to the number of normal readings per sensor.

## 10.4 False Positive Temperature Distribution

All 18 false-positive temperatures fell between 20.01°C and 20.17°C.

The expected normal temperature range was 20–30°C.

Therefore, all 18 readings were within the valid normal temperature range.

This is an important observation because Isolation Forest classified readings near the lower boundary of the normal temperature range as anomalies.

## 10.5 Possible Explanation

Isolation Forest learns statistical patterns from the training data rather than applying fixed physical temperature limits.

A reading can be within the expected operating range but still be unusual relative to the distribution learned during training.

One possible explanation is that temperatures near 20°C were relatively uncommon in the training data.

This hypothesis requires further investigation by comparing training temperature distributions separately for each sensor.

No conclusion about the exact cause has been established yet.

---

# 11. Visualizations Generated

The following visualizations were created during the experiments.

| Visualization | Purpose |
|---|---|
| 01_performance_comparison.png | Compare precision, recall and F1 across detectors |
| 02_confusion_matrix_*.png | Visualize the confusion matrix of each detector |
| 03_classification_errors.png | Compare false positives and false negatives |
| 04_errors_*.png | Display classification errors against reading IDs and temperatures |
| 05_missed_anomalies.png | Compare anomalies missed by the detectors |
| 06_false_positive_analysis.png | Analyze false positives by detector, sensor and temperature |

All visualizations are stored in the `charts/` directory.

---

# 12. Key Findings Across Both Experiments

## 12.1 Original Z-score

Strengths:

- Simple statistical approach.
- No false positives in either experiment.
- Perfect detection on the initial clearly separated dataset.

Limitations:

- Missed 22 anomalies in Experiment 2.
- Moderate deviations may not exceed the configured Z-score threshold.
- Includes the current observation in its own baseline.

## 12.2 Improved Z-score

Strengths:

- Uses only previous observations to evaluate the current reading.
- Better represents a historical-baseline streaming approach.
- No false positives in either experiment.

Limitations:

- Missed the same 22 anomalies as the original Z-score.
- Did not improve classification metrics in Experiment 2 with the current configuration.

## 12.3 Isolation Forest

Strengths:

- Detected 61 of 65 anomalies in Experiment 2.
- Achieved the highest recall.
- Achieved the highest F1 score among the three detectors.

Limitations:

- Generated 18 false positives in Experiment 2.
- Precision was lower than both Z-score implementations.
- Some normal readings near 20°C were classified as anomalies.
- Requires further investigation of the training distribution and decision threshold.

---

# 13. Overall Experimental Conclusion

The experiments demonstrate that detector performance changes significantly depending on how clearly anomalies are separated from normal observations.

In Experiment 1, all three detectors achieved perfect recall.

However, the dataset contained clearly separated normal and anomalous temperature values.

Experiment 2 introduced more moderate anomalies and exposed differences between the algorithms.

The Z-score detectors produced no false positives but missed 22 anomalies.

Isolation Forest detected more anomalies, missing only 4, but generated 18 false positives.

Isolation Forest achieved the highest F1 score of 0.8472 in Experiment 2, compared with 0.7963 for both Z-score implementations.

Therefore, Isolation Forest currently provides the best F1 score on the challenging dataset.

However, it should not yet be considered the final selected detector.

Additional investigation and tuning are required to understand its false positives and determine whether a better precision-recall trade-off can be achieved.

These findings are based on controlled synthetic datasets and should not be interpreted as proof of performance on real industrial sensor telemetry.

---

# 14. Next Steps

The next phases will focus on improving and validating the anomaly detection approach.

## Phase 1: Complete False Positive Investigation

- [x] Compare false positives across all detectors.
- [x] Identify false-positive reading IDs.
- [x] Analyze false positives by sensor.
- [x] Analyze false-positive temperature values.
- [ ] Compare false positives with normal training temperature distributions.
- [ ] Investigate sensor-specific temperature patterns.

## Phase 2: Detector Improvement and Tuning

After completing the false-positive investigation:

- Evaluate different Isolation Forest contamination values.
- Compare precision, recall and F1 across configurations.
- Experiment with rolling-window Z-score detection.
- Test different rolling-window sizes.
- Compare different Z-score thresholds.
- Compare the improved Z-score and Isolation Forest under consistent evaluation conditions.
- Select a detector based on the desired false-alarm and missed-anomaly trade-off.

## Phase 3: Kafka Integration

Once offline evaluation is complete:

- Integrate the selected detector into the Kafka anomaly detection consumer.
- Publish sensor readings through Kafka.
- Process readings in real time.
- Publish anomaly alerts to the anomaly-alerts topic.
- Persist readings and alerts in PostgreSQL.

## Phase 4: End-to-End Validation

- Validate FastAPI endpoints.
- Validate React dashboard updates.
- Verify anomaly alert persistence.
- Test normal and challenging sensor data.
- Measure end-to-end detection latency.

## Phase 5: Reliability and Performance

- Test consumer recovery.
- Test retry behavior.
- Investigate duplicate message handling.
- Validate Kafka offset management.
- Measure throughput and detection latency.
- Document system limitations and performance.

## Phase 6: Real Telemetry Extension

After completing the simulated sensor pipeline, extend the evaluation using NASA SMAP/MSL telemetry datasets.

This will help assess how the anomaly detection approach behaves on real spacecraft telemetry rather than only synthetic temperature readings.
