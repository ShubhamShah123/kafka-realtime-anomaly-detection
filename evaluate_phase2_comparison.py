"""
PHASE 2 - FAIR FINAL-TEST COMPARISON

Evaluates:
1. Original Z-score (current reading included in baseline)
2. Improved Z-score (previous readings only)
3. Isolation Forest (default threshold = 0.000)
4. Isolation Forest (validation-selected threshold = -0.020)

All detectors use the same chronological training and final-test datasets.

Inputs:
    challenging_if_train.csv
    challenging_if_test.csv

Outputs:
    phase2_final_test_predictions.csv
    phase2_final_test_metrics.csv
    charts/phase2_detector_comparison.png
    charts/phase2_confusion_matrices.png
    PHASE2_EXPERIMENT_FINDINGS.md
"""

import csv
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest


# ============================================================
# CONFIGURATION
# ============================================================

TRAIN_FILE = Path("./challenging_if_train.csv")
TEST_FILE = Path("./challenging_if_test.csv")

OUTPUT_PREDICTIONS = Path("./phase2_final_test_predictions.csv")
OUTPUT_METRICS = Path("./phase2_final_test_metrics.csv")
REPORT_FILE = Path("./PHASE2_EXPERIMENT_FINDINGS.md")

CHART_DIR = Path("./experiment2_charts")

ZSCORE_THRESHOLD = 2.0
IF_DEFAULT_THRESHOLD = 0.0
IF_SELECTED_THRESHOLD = -0.020

IF_CONTAMINATION = 0.05
RANDOM_STATE = 42

MIN_STD = 0.01


# ============================================================
# CSV HELPERS
# ============================================================

def parse_bool(value):
    """Convert common CSV boolean representations to bool."""
    return str(value).strip().lower() in {
        "true", "1", "yes", "y"
    }


def read_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")

    with path.open("r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def get_actual_label(row):
    """Support either is_anomaly or actual_anomaly column names."""
    if "is_anomaly" in row:
        return parse_bool(row["is_anomaly"])

    if "actual_anomaly" in row:
        return parse_bool(row["actual_anomaly"])

    raise KeyError(
        "Could not find 'is_anomaly' or 'actual_anomaly' in test CSV."
    )


def get_temperature(row):
    return float(row["temperature"])


# ============================================================
# METRICS
# ============================================================

def calculate_metrics(actual, predicted):
    tp = sum(a and p for a, p in zip(actual, predicted))
    fp = sum((not a) and p for a, p in zip(actual, predicted))
    tn = sum((not a) and (not p) for a, p in zip(actual, predicted))
    fn = sum(a and (not p) for a, p in zip(actual, predicted))

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0

    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall)
        else 0.0
    )

    accuracy = (tp + tn) / len(actual) if actual else 0.0

    return {
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp,
        "Precision": precision,
        "Recall": recall,
        "F1": f1,
        "Accuracy": accuracy,
    }


# ============================================================
# Z-SCORE
# ============================================================

def calculate_z_score(temperature, history):
    """
    Calculate absolute Z-score using the supplied history.

    Uses population standard deviation (ddof=0).
    A minimum standard deviation prevents division by zero
    or extremely small standard deviations.
    """
    mean = float(np.mean(history))
    std = float(np.std(history, ddof=0))

    if std < MIN_STD:
        std = MIN_STD

    return abs(temperature - mean) / std


def evaluate_zscore(train_rows, test_rows, include_current):
    """
    Build per-sensor histories from training readings.

    Original Z-score:
        Add current reading before calculating its Z-score.

    Improved Z-score:
        Calculate Z-score using previous readings,
        then append current reading.
    """
    histories = {}

    for row in train_rows:
        sensor_id = row["sensor_id"]
        temperature = get_temperature(row)

        histories.setdefault(sensor_id, []).append(temperature)

    scores = []
    predictions = []

    for row in test_rows:
        sensor_id = row["sensor_id"]
        temperature = get_temperature(row)

        if sensor_id not in histories:
            raise ValueError(
                f"No training history found for {sensor_id}"
            )

        history = histories[sensor_id]

        if include_current:
            # Original approach: current reading participates
            # in the baseline used to score itself.
            history.append(temperature)
            score = calculate_z_score(temperature, history)
        else:
            # Improved approach: score against previous readings.
            score = calculate_z_score(temperature, history)
            history.append(temperature)

        prediction = score > ZSCORE_THRESHOLD

        scores.append(score)
        predictions.append(prediction)

    return scores, predictions


# ============================================================
# ISOLATION FOREST
# ============================================================

def train_isolation_forest(train_rows):
    """Train one Isolation Forest model per sensor."""
    sensor_temperatures = {}

    for row in train_rows:
        sensor_id = row["sensor_id"]
        temperature = get_temperature(row)

        sensor_temperatures.setdefault(sensor_id, []).append(
            temperature
        )

    models = {}

    for sensor_id, temperatures in sensor_temperatures.items():
        model = IsolationForest(
            contamination=IF_CONTAMINATION,
            random_state=RANDOM_STATE,
        )

        model.fit(np.array(temperatures).reshape(-1, 1))
        models[sensor_id] = model

    return models


def evaluate_isolation_forest(models, test_rows):
    """Generate anomaly scores and predictions using threshold 0."""
    scores = []
    default_predictions = []

    for row in test_rows:
        sensor_id = row["sensor_id"]
        temperature = get_temperature(row)

        if sensor_id not in models:
            raise ValueError(
                f"No Isolation Forest model found for {sensor_id}"
            )

        model = models[sensor_id]

        score = float(
            model.decision_function([[temperature]])[0]
        )

        # sklearn's default decision boundary is zero.
        prediction = score < IF_DEFAULT_THRESHOLD

        scores.append(score)
        default_predictions.append(prediction)

    return scores, default_predictions


# ============================================================
# EVALUATION AND OUTPUT
# ============================================================

def save_predictions(test_rows, actual, results):
    fieldnames = [
        "id",
        "sensor_id",
        "temperature",
        "actual_anomaly",
        "original_zscore",
        "original_zscore_prediction",
        "improved_zscore",
        "improved_zscore_prediction",
        "if_anomaly_score",
        "if_default_prediction",
        "if_selected_prediction",
    ]

    with OUTPUT_PREDICTIONS.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for i, row in enumerate(test_rows):
            writer.writerow({
                "id": row.get("id", i),
                "sensor_id": row["sensor_id"],
                "temperature": row["temperature"],
                "actual_anomaly": actual[i],
                "original_zscore": results["original_zscore"][0][i],
                "original_zscore_prediction":
                    results["original_zscore"][1][i],
                "improved_zscore": results["improved_zscore"][0][i],
                "improved_zscore_prediction":
                    results["improved_zscore"][1][i],
                "if_anomaly_score": results["isolation_forest"][0][i],
                "if_default_prediction":
                    results["if_default"][i],
                "if_selected_prediction":
                    results["if_selected"][i],
            })


def save_metrics(metrics_by_detector):
    fieldnames = [
        "Detector",
        "TN",
        "FP",
        "FN",
        "TP",
        "Precision",
        "Recall",
        "F1",
        "Accuracy",
    ]

    with OUTPUT_METRICS.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for detector, metrics in metrics_by_detector.items():
            writer.writerow({
                "Detector": detector,
                **metrics,
            })


# ============================================================
# CHARTS
# ============================================================

def create_charts(metrics_by_detector, actual, predictions_by_detector):
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    names = list(metrics_by_detector.keys())

    # --------------------------------------------------------
    # Chart 1: Precision, Recall and F1 comparison
    # --------------------------------------------------------

    x = np.arange(len(names))
    width = 0.24

    precision = [
        metrics_by_detector[name]["Precision"] for name in names
    ]
    recall = [
        metrics_by_detector[name]["Recall"] for name in names
    ]
    f1 = [
        metrics_by_detector[name]["F1"] for name in names
    ]

    fig, ax = plt.subplots(figsize=(12, 6))

    ax.bar(x - width, precision, width, label="Precision")
    ax.bar(x, recall, width, label="Recall")
    ax.bar(x + width, f1, width, label="F1-score")

    ax.set_ylabel("Score")
    ax.set_title("Phase 2 - Final Test Detector Comparison")
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=15, ha="right")
    ax.set_ylim(0, 1.10)
    ax.legend()
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(
        CHART_DIR / "phase2_detector_comparison.png",
        dpi=150
    )
    plt.close(fig)

    # --------------------------------------------------------
    # Chart 2: Confusion matrices
    # --------------------------------------------------------

    fig, axes = plt.subplots(
        2, 2, figsize=(10, 9)
    )

    for ax, name in zip(axes.flatten(), names):
        predicted = predictions_by_detector[name]

        tn = sum(
            (not a) and (not p)
            for a, p in zip(actual, predicted)
        )
        fp = sum(
            (not a) and p
            for a, p in zip(actual, predicted)
        )
        fn = sum(
            a and (not p)
            for a, p in zip(actual, predicted)
        )
        tp = sum(
            a and p
            for a, p in zip(actual, predicted)
        )

        matrix = np.array([
            [tn, fp],
            [fn, tp],
        ])

        ax.imshow(matrix, cmap="Blues")

        ax.set_title(name)
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(["Normal", "Anomaly"])
        ax.set_yticklabels(["Normal", "Anomaly"])
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Actual")

        for r in range(2):
            for c in range(2):
                ax.text(
                    c, r, str(matrix[r, c]),
                    ha="center",
                    va="center",
                    fontsize=13
                )

    fig.suptitle("Phase 2 - Final Test Confusion Matrices")
    fig.tight_layout()
    fig.savefig(
        CHART_DIR / "phase2_confusion_matrices.png",
        dpi=150
    )
    plt.close(fig)


# ============================================================
# MARKDOWN REPORT
# ============================================================

def generate_markdown_report(
    train_rows,
    test_rows,
    actual,
    metrics_by_detector,
):
    normal_count = sum(not value for value in actual)
    anomaly_count = sum(actual)

    train_anomalies = sum(
        parse_bool(row["is_anomaly"])
        for row in train_rows
    )
    train_normals = len(train_rows) - train_anomalies

    lines = [
        "# Phase 2 - Experiment Findings",
        "",
        "## 1. Objective",
        "",
        "Evaluate and compare statistical and machine-learning "
        "anomaly detectors on controlled synthetic sensor readings. "
        "The final comparison uses the same chronological training "
        "and final-test datasets for every detector.",
        "",
        "## 2. Dataset",
        "",
        "| Dataset | Total readings | Normal | Anomalies |",
        "|---|---:|---:|---:|",
        f"| Training | {len(train_rows)} | {train_normals} "
        f"| {train_anomalies} |",
        f"| Final test | {len(test_rows)} | {normal_count} "
        f"| {anomaly_count} |",
        "",
        "The data is synthetic and was generated to test detector "
        "behavior under controlled temperature ranges. It should "
        "not be interpreted as real industrial telemetry.",
        "",
        "## 3. Dataset split and evaluation methodology",
        "",
        "- Chronological 60/20/20 split: training, validation, "
        "and final test.",
        "- Models are fitted using training data only.",
        "- Validation was used to select the Isolation Forest "
        "decision threshold.",
        "- The final test set was not used for threshold selection.",
        "- All four configurations below are evaluated on the "
        "same final-test readings.",
        "",
        "## 4. Detector configurations",
        "",
        "| Detector | Configuration |",
        "|---|---|",
        "| Original Z-score | Per-sensor expanding history; "
        "current reading included in baseline; threshold > 2.0 |",
        "| Improved Z-score | Per-sensor previous readings only; "
        "current reading added after scoring; threshold > 2.0 |",
        "| Isolation Forest (default) | One model per sensor; "
        "contamination=0.05; random_state=42; score < 0.000 |",
        "| Isolation Forest (selected) | Same trained models; "
        "validation-selected threshold; score < -0.020 |",
        "",
        "## 5. Final-test results",
        "",
        "| Detector | TN | FP | FN | TP | Precision | Recall | F1 | Accuracy |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for name, metrics in metrics_by_detector.items():
        lines.append(
            f"| {name} "
            f"| {metrics['TN']} "
            f"| {metrics['FP']} "
            f"| {metrics['FN']} "
            f"| {metrics['TP']} "
            f"| {metrics['Precision']:.4f} "
            f"| {metrics['Recall']:.4f} "
            f"| {metrics['F1']:.4f} "
            f"| {metrics['Accuracy']:.4f} |"
        )

    lines.extend([
        "",
        "## 6. Visual comparison",
        "",
        "### Precision, recall and F1",
        "",
        "![Detector comparison](./charts/phase2_detector_comparison.png)",
        "",
        "### Confusion matrices",
        "",
        "![Confusion matrices](./charts/phase2_confusion_matrices.png)",
        "",
        "## 7. Interpretation",
        "",
        "Use the final-test results above to compare the trade-off "
        "between false alarms and missed anomalies.",
        "",
        "- Precision measures how many predicted anomalies were "
        "actual anomalies.",
        "- Recall measures how many actual anomalies were detected.",
        "- F1-score balances precision and recall.",
        "- False positives represent normal readings incorrectly "
        "flagged as anomalies.",
        "- False negatives represent actual anomalies that were missed.",
        "",
        "The preferred detector depends on the operational cost of "
        "false alarms versus missed anomalies. F1-score alone does "
        "not establish production suitability.",
        "",
        "## 8. Validation threshold selection",
        "",
        "Isolation Forest threshold -0.020 was selected on the "
        "chronological validation set. Among the tested thresholds, "
        "it achieved the highest validation F1-score:",
        "",
        "- Validation precision: 1.0000",
        "- Validation recall: 0.8958",
        "- Validation F1-score: 0.9451",
        "- Validation TN=915, FP=0, FN=5, TP=43",
        "",
        "This threshold was frozen before evaluating the final-test "
        "period. The final-test metrics are reported separately above.",
        "",
        "## 9. Limitations",
        "",
        "1. The readings are synthetic, not measurements from "
        "physical industrial sensors.",
        "2. The experiments use temperature as the detector input.",
        "3. The Z-score threshold and Isolation Forest parameters "
        "are specific to this experiment.",
        "4. The results do not establish performance under sensor "
        "drift, missing data, communication failures, or changing "
        "operating conditions.",
        "5. A separate operational evaluation is required before "
        "production deployment.",
        "",
        "## 10. Phase 2 conclusion",
        "",
        "The final comparison provides a fair evaluation of the four "
        "detector configurations on one chronological holdout period. "
        "Use the confusion matrices and precision/recall trade-offs "
        "to decide which detector should proceed to the next phase. "
        "Do not claim real-world production readiness from this "
        "synthetic experiment.",
        "",
        "## 11. Generated files",
        "",
        "- `phase2_final_test_predictions.csv`",
        "- `phase2_final_test_metrics.csv`",
        "- `charts/phase2_detector_comparison.png`",
        "- `charts/phase2_confusion_matrices.png`",
        "- `PHASE2_EXPERIMENT_FINDINGS.md`",
        "",
    ])

    REPORT_FILE.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 65)
    print("PHASE 2 - FAIR FINAL-TEST DETECTOR COMPARISON")
    print("=" * 65)

    train_rows = read_csv(TRAIN_FILE)
    test_rows = read_csv(TEST_FILE)

    if not train_rows or not test_rows:
        raise ValueError("Training or test CSV is empty.")

    actual = [get_actual_label(row) for row in test_rows]

    print(f"Training readings : {len(train_rows)}")
    print(f"Final test readings: {len(test_rows)}")
    print(f"Actual normal     : {sum(not x for x in actual)}")
    print(f"Actual anomalies  : {sum(actual)}")

    # 1. Original Z-score
    original_scores, original_predictions = evaluate_zscore(
        train_rows,
        test_rows,
        include_current=True,
    )

    # 2. Improved Z-score
    improved_scores, improved_predictions = evaluate_zscore(
        train_rows,
        test_rows,
        include_current=False,
    )

    # 3. Train Isolation Forest models using training data only
    models = train_isolation_forest(train_rows)

    # 4. Generate Isolation Forest scores
    if_scores, if_default_predictions = evaluate_isolation_forest(
        models,
        test_rows,
    )

    # 5. Apply frozen validation-selected threshold
    if_selected_predictions = [
        score < IF_SELECTED_THRESHOLD
        for score in if_scores
    ]

    results = {
        "original_zscore": (
            original_scores,
            original_predictions
        ),
        "improved_zscore": (
            improved_scores,
            improved_predictions
        ),
        "isolation_forest": (
            if_scores,
            if_default_predictions
        ),
        "if_default": if_default_predictions,
        "if_selected": if_selected_predictions,
    }

    predictions_by_detector = {
        "Original Z-score": original_predictions,
        "Improved Z-score": improved_predictions,
        "Isolation Forest (0.000)": if_default_predictions,
        "Isolation Forest (-0.020)": if_selected_predictions,
    }

    metrics_by_detector = {
        name: calculate_metrics(actual, predictions)
        for name, predictions in predictions_by_detector.items()
    }

    # Save all outputs
    save_predictions(test_rows, actual, results)
    save_metrics(metrics_by_detector)

    create_charts(
        metrics_by_detector,
        actual,
        predictions_by_detector,
    )

    generate_markdown_report(
        train_rows,
        test_rows,
        actual,
        metrics_by_detector,
    )

    # Print comparison
    print("\n" + "=" * 65)
    print("FINAL TEST COMPARISON")
    print("=" * 65)

    print(
        f"{'Detector':<30}"
        f"{'TN':>6}{'FP':>6}{'FN':>6}{'TP':>6}"
        f"{'Precision':>12}{'Recall':>10}{'F1':>10}"
    )

    print("-" * 92)

    for name, metrics in metrics_by_detector.items():
        print(
            f"{name:<30}"
            f"{metrics['TN']:>6}"
            f"{metrics['FP']:>6}"
            f"{metrics['FN']:>6}"
            f"{metrics['TP']:>6}"
            f"{metrics['Precision']:>12.4f}"
            f"{metrics['Recall']:>10.4f}"
            f"{metrics['F1']:>10.4f}"
        )

    print("\n" + "=" * 65)
    print("OUTPUTS GENERATED")
    print("=" * 65)
    print(f"Predictions : {OUTPUT_PREDICTIONS}")
    print(f"Metrics     : {OUTPUT_METRICS}")
    print(f"Charts      : {CHART_DIR}")
    print(f"Report      : {REPORT_FILE}")
    print("=" * 65)


if __name__ == "__main__":
    main()