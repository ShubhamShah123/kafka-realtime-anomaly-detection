
import csv
import os
from collections import defaultdict
from statistics import mean, median

import matplotlib.pyplot as plt

PREDICTIONS_FILE = "./challenging_isolation_forest_predictions.csv"
CHART_DIR = "./experiment2_charts"

os.makedirs(CHART_DIR, exist_ok=True)


def load_predictions(filename):
    groups = defaultdict(lambda: {"scores": [], "temperatures": []})

    with open(filename, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            actual = row["actual_anomaly"].lower() == "true"
            predicted = row["predicted_anomaly"].lower() == "true"

            score = float(row["anomaly_score"])
            temperature = float(row["temperature"])

            if actual and predicted:
                group = "TP"
            elif not actual and predicted:
                group = "FP"
            elif not actual and not predicted:
                group = "TN"
            else:
                group = "FN"

            groups[group]["scores"].append(score)
            groups[group]["temperatures"].append(temperature)

    return groups


groups = load_predictions(PREDICTIONS_FILE)

print("\n" + "=" * 75)
print("ISOLATION FOREST ANOMALY SCORE ANALYSIS")
print("=" * 75)

group_order = ["TN", "FP", "TP", "FN"]

for group in group_order:
    scores = groups[group]["scores"]

    print(f"\n{group} - Count: {len(scores)}")
    print("-" * 55)

    if not scores:
        print("No readings")
        continue

    print(f"Minimum score : {min(scores):.6f}")
    print(f"Maximum score : {max(scores):.6f}")
    print(f"Mean score    : {mean(scores):.6f}")
    print(f"Median score  : {median(scores):.6f}")


# Chart 1: Anomaly score distribution
plt.figure(figsize=(10, 6))

score_data = [
    groups[group]["scores"]
    for group in group_order
]

plt.boxplot(score_data, tick_labels=group_order, showmeans=True)
plt.axhline(y=0, linestyle="--", label="Decision boundary")

plt.title("Isolation Forest Anomaly Score Distribution")
plt.xlabel("Prediction Category")
plt.ylabel("Decision Function Score")
plt.legend()
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()
plt.savefig(
    os.path.join(CHART_DIR, "08_anomaly_score_distribution.png"),
    dpi=300
)
plt.show()


# Chart 2: Temperature vs anomaly score
plt.figure(figsize=(11, 6))

for group in group_order:
    temperatures = groups[group]["temperatures"]
    scores = groups[group]["scores"]

    if scores:
        plt.scatter(
            temperatures,
            scores,
            label=group,
            alpha=0.7
        )

plt.axhline(y=0, linestyle="--", label="Decision boundary")

plt.title("Temperature vs Isolation Forest Anomaly Score")
plt.xlabel("Temperature (°C)")
plt.ylabel("Anomaly Score")
plt.legend()
plt.grid(alpha=0.3)

plt.tight_layout()
plt.savefig(
    os.path.join(CHART_DIR, "09_temperature_vs_anomaly_score.png"),
    dpi=300
)

print("\nCharts saved in:", CHART_DIR)
