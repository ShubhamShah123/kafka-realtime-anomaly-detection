import csv
import os
import matplotlib.pyplot as plt
from collections import Counter

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

FILES = {
    "Z-score": "./challenging_zscore_predictions.csv",
    "Improved Z-score": "./challenging_improved_zscore_predictions.csv",
    "Isolation Forest": "./challenging_isolation_forest_predictions.csv",
}

OUTPUT_DIR = "./experiment2_charts"

os.makedirs(OUTPUT_DIR, exist_ok=True)


# --------------------------------------------------
# LOAD PREDICTIONS
# --------------------------------------------------

def load_predictions(filename, detector):
    rows = []

    with open(filename, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:

            if detector == "Isolation Forest":
                actual = row["actual_anomaly"].lower() == "true"
                predicted = row["predicted_anomaly"].lower() == "true"
            else:
                actual = row["actual"].lower() == "true"
                predicted = row["predicted"].lower() == "true"

            rows.append({
                "id": int(row["id"]),
                "sensor_id": row["sensor_id"],
                "temperature": float(row["temperature"]),
                "actual": actual,
                "predicted": predicted,
            })

    return rows


data = {
    detector: load_predictions(filename, detector)
    for detector, filename in FILES.items()
}


# --------------------------------------------------
# CALCULATE METRICS
# --------------------------------------------------

metrics = {}

for detector, rows in data.items():

    tp = sum(r["actual"] and r["predicted"] for r in rows)
    tn = sum(not r["actual"] and not r["predicted"] for r in rows)
    fp = sum(not r["actual"] and r["predicted"] for r in rows)
    fn = sum(r["actual"] and not r["predicted"] for r in rows)

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    metrics[detector] = {
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "Precision": precision,
        "Recall": recall,
        "F1-score": f1,
    }


# --------------------------------------------------
# CHART 1: PERFORMANCE COMPARISON
# --------------------------------------------------

detectors = list(metrics.keys())
metric_names = ["Precision", "Recall", "F1-score"]

x = list(range(len(detectors)))
width = 0.23

fig, ax = plt.subplots(figsize=(10, 6))

for i, metric in enumerate(metric_names):

    values = [metrics[d][metric] for d in detectors]

    positions = [
        pos + (i - 1) * width
        for pos in x
    ]

    bars = ax.bar(positions, values, width, label=metric)

    ax.bar_label(
        bars,
        fmt="%.2f",
        padding=3,
        fontsize=9
    )

ax.set_title("Experiment 2 - Model Performance Comparison")
ax.set_ylabel("Score")
ax.set_ylim(0, 1.15)
ax.set_xticks(x)
ax.set_xticklabels(detectors)
ax.legend()
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/01_performance_comparison.png", dpi=150)
plt.close(fig)


# --------------------------------------------------
# CHART 2: CONFUSION MATRICES
# --------------------------------------------------

for detector, values in metrics.items():

    matrix = [
        [values["TN"], values["FP"]],
        [values["FN"], values["TP"]],
    ]

    fig, ax = plt.subplots(figsize=(6, 5))

    image = ax.imshow(matrix, cmap="Blues")

    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])

    ax.set_xticklabels(["Normal", "Anomaly"])
    ax.set_yticklabels(["Normal", "Anomaly"])

    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("Actual Label")
    ax.set_title(f"{detector} - Confusion Matrix")

    labels = [
        ["TN", "FP"],
        ["FN", "TP"],
    ]

    for i in range(2):
        for j in range(2):

            ax.text(
                j, i,
                f"{labels[i][j]}\n{matrix[i][j]}",
                ha="center",
                va="center",
                fontsize=13
            )

    fig.colorbar(image, ax=ax)
    fig.tight_layout()

    filename = detector.lower().replace(" ", "_")
    fig.savefig(
        f"{OUTPUT_DIR}/02_confusion_matrix_{filename}.png",
        dpi=150
    )

    plt.close(fig)


# --------------------------------------------------
# CHART 3: FALSE POSITIVES VS FALSE NEGATIVES
# --------------------------------------------------

fp_values = [metrics[d]["FP"] for d in detectors]
fn_values = [metrics[d]["FN"] for d in detectors]

x = list(range(len(detectors)))
width = 0.35

fig, ax = plt.subplots(figsize=(9, 5))

bars1 = ax.bar(
    [p - width / 2 for p in x],
    fp_values,
    width,
    label="False Positives"
)

bars2 = ax.bar(
    [p + width / 2 for p in x],
    fn_values,
    width,
    label="False Negatives"
)

ax.bar_label(bars1, padding=3)
ax.bar_label(bars2, padding=3)

ax.set_title("False Positives vs False Negatives")
ax.set_ylabel("Number of readings")
ax.set_xticks(x)
ax.set_xticklabels(detectors)
ax.legend()
ax.grid(axis="y", alpha=0.3)

fig.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/03_classification_errors.png", dpi=150)
plt.close(fig)


# --------------------------------------------------
# CHART 4: FALSE POSITIVES AND FALSE NEGATIVES
# BY READING ID AND TEMPERATURE
# --------------------------------------------------

for detector, rows in data.items():

    false_positives = [
        r for r in rows
        if not r["actual"] and r["predicted"]
    ]

    false_negatives = [
        r for r in rows
        if r["actual"] and not r["predicted"]
    ]

    fig, ax = plt.subplots(figsize=(12, 5))

    if false_positives:
        ax.scatter(
            [r["id"] for r in false_positives],
            [r["temperature"] for r in false_positives],
            marker="o",
            label="False Positive",
            s=55
        )

    if false_negatives:
        ax.scatter(
            [r["id"] for r in false_negatives],
            [r["temperature"] for r in false_negatives],
            marker="x",
            label="False Negative",
            s=65
        )

    ax.axhline(30, linestyle="--", label="Normal range boundary")

    ax.set_title(f"{detector} - Misclassified Readings")
    ax.set_xlabel("Reading ID")
    ax.set_ylabel("Temperature (°C)")
    ax.legend()
    ax.grid(alpha=0.3)

    fig.tight_layout()

    filename = detector.lower().replace(" ", "_")

    fig.savefig(
        f"{OUTPUT_DIR}/04_errors_{filename}.png",
        dpi=150
    )

    plt.close(fig)


# --------------------------------------------------
# CHART 5: WHICH ANOMALIES DID EACH MODEL MISS?
# --------------------------------------------------

actual_anomalies = {
    r["id"]: r
    for r in data["Z-score"]
    if r["actual"]
}

fig, ax = plt.subplots(figsize=(12, 6))

colors = {
    "Z-score": "tab:blue",
    "Improved Z-score": "tab:orange",
    "Isolation Forest": "tab:green",
}

offsets = {
    "Z-score": -0.2,
    "Improved Z-score": 0,
    "Isolation Forest": 0.2,
}

for detector, rows in data.items():

    missed = [
        r for r in rows
        if r["actual"] and not r["predicted"]
    ]

    ax.scatter(
        [r["id"] for r in missed],
        [r["temperature"] for r in missed],
        label=detector,
        color=colors[detector],
        marker="x",
        s=85
    )

ax.axhline(30, linestyle="--", label="Normal range boundary")

ax.set_title("Anomalies Missed by Each Detector")
ax.set_xlabel("Reading ID")
ax.set_ylabel("Temperature (°C)")
ax.legend()
ax.grid(alpha=0.3)

fig.tight_layout()
fig.savefig(f"{OUTPUT_DIR}/05_missed_anomalies.png", dpi=150)
plt.close(fig)


# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

print("\n" + "=" * 60)
print("EXPERIMENT 2 VISUALIZATION COMPLETE")
print("=" * 60)

for detector, values in metrics.items():

    print(f"\n{detector}")

    for key, value in values.items():

        if key in ["Precision", "Recall", "F1-score"]:
            print(f"{key:12}: {value:.4f}")
        else:
            print(f"{key:12}: {value}")

print(f"\nCharts saved in: {OUTPUT_DIR}")
