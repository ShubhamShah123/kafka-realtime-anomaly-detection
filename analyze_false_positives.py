
import csv
import os
from collections import Counter

import matplotlib.pyplot as plt


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

FILES = {
    "Z-SCORE": "./challenging_zscore_predictions.csv",
    "IMPROVED Z-SCORE": "./challenging_improved_zscore_predictions.csv",
    "ISOLATION FOREST": "./challenging_isolation_forest_predictions.csv",
}

CHART_DIR = "./experiment2_charts"
CHART_PATH = os.path.join(
    CHART_DIR,
    "06_false_positive_analysis.png"
)


# --------------------------------------------------
# LOAD FALSE POSITIVES
# --------------------------------------------------

def load_false_positives(filename, detector):
    false_positives = []

    with open(filename, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:

            if detector == "ISOLATION FOREST":
                actual = row["actual_anomaly"].lower() == "true"
                predicted = row["predicted_anomaly"].lower() == "true"
            else:
                actual = row["actual"].lower() == "true"
                predicted = row["predicted"].lower() == "true"

            # False Positive = Actual Normal + Predicted Anomaly
            if not actual and predicted:
                false_positives.append({
                    "id": int(row["id"]),
                    "sensor_id": row["sensor_id"],
                    "temperature": float(row["temperature"]),
                })

    return false_positives


# --------------------------------------------------
# ANALYZE FALSE POSITIVES
# --------------------------------------------------

false_positives = {
    detector: load_false_positives(filename, detector)
    for detector, filename in FILES.items()
}


print("\n" + "=" * 65)
print("FALSE POSITIVE COMPARISON")
print("=" * 65)

for detector, rows in false_positives.items():
    print(f"{detector:25}: {len(rows)} false positives")


print("\nFALSE POSITIVE DETAILS")
print("-" * 65)

for detector, rows in false_positives.items():

    print(f"\n{detector}")

    if not rows:
        print("No false positives found.")
        continue

    for row in rows:
        print(
            f"ID: {row['id']}, "
            f"Sensor: {row['sensor_id']}, "
            f"Temperature: {row['temperature']}"
        )


# --------------------------------------------------
# CREATE CHARTS
# --------------------------------------------------

os.makedirs(CHART_DIR, exist_ok=True)

fig, axes = plt.subplots(1, 3, figsize=(19, 6))


# Chart 1: False positives per detector

detectors = list(false_positives.keys())
fp_counts = [
    len(false_positives[detector])
    for detector in detectors
]

axes[0].bar(detectors, fp_counts)

axes[0].set_title("False Positives per Detector")
axes[0].set_ylabel("Number of False Positives")
axes[0].tick_params(axis="x", rotation=20)

for i, count in enumerate(fp_counts):
    axes[0].text(i, count, str(count), ha="center", va="bottom")


# Chart 2: False positives per sensor

sensor_ids = sorted({
    row["sensor_id"]
    for rows in false_positives.values()
    for row in rows
})

detectors_with_fp = [
    detector
    for detector in detectors
    if false_positives[detector]
]

if sensor_ids and detectors_with_fp:

    x_positions = list(range(len(sensor_ids)))
    bar_width = 0.8 / len(detectors_with_fp)

    for i, detector in enumerate(detectors_with_fp):

        sensor_counts = Counter(
            row["sensor_id"]
            for row in false_positives[detector]
        )

        values = [
            sensor_counts.get(sensor, 0)
            for sensor in sensor_ids
        ]

        offsets = [
            x + (i - (len(detectors_with_fp) - 1) / 2) * bar_width
            for x in x_positions
        ]

        axes[1].bar(
            offsets,
            values,
            width=bar_width,
            label=detector
        )

    axes[1].set_xticks(x_positions)
    axes[1].set_xticklabels(sensor_ids)
    axes[1].set_title("False Positives per Sensor")
    axes[1].set_ylabel("Number of False Positives")
    axes[1].legend()

else:
    axes[1].set_title("False Positives per Sensor")
    axes[1].text(
        0.5, 0.5,
        "No false positives found",
        ha="center",
        va="center"
    )


# Chart 3: False-positive temperature vs reading ID

for detector in detectors:

    rows = false_positives[detector]

    if not rows:
        continue

    reading_ids = [row["id"] for row in rows]
    temperatures = [row["temperature"] for row in rows]

    axes[2].scatter(
        reading_ids,
        temperatures,
        label=detector,
        alpha=0.8
    )


axes[2].axhspan(
    20,
    30,
    alpha=0.12,
    label="Normal temperature range (20–30°C)"
)

axes[2].set_title("False-Positive Temperature Distribution")
axes[2].set_xlabel("Reading ID")
axes[2].set_ylabel("Temperature (°C)")
axes[2].legend()


# --------------------------------------------------
# SAVE CHART
# --------------------------------------------------

fig.suptitle(
    "Experiment 2 - False Positive Analysis",
    fontsize=15
)

plt.tight_layout()

plt.savefig(
    CHART_PATH,
    dpi=300,
    bbox_inches="tight"
)


print("\n" + "=" * 65)
print(f"Chart saved successfully: {CHART_PATH}")
print("=" * 65)
