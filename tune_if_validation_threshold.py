
import csv

from sklearn.metrics import (
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score
)

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

VALIDATION_FILE = "./challenging_if_validation_predictions.csv"
OUTPUT_FILE = "./challenging_if_validation_threshold_results.csv"

# Lower threshold = more conservative
# Higher threshold = more sensitive
THRESHOLDS = [
    -0.040,
    -0.030,
    -0.020,
    -0.015,
    -0.010,
    -0.005,
    0.000,
    0.005,
    0.010,
    0.015,
    0.020,
    0.030,
    0.040,
    0.050,
    0.060
]

# --------------------------------------------------
# 2. Load validation predictions
# --------------------------------------------------

actual_labels = []
anomaly_scores = []

with open(VALIDATION_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:

        actual = row["actual_anomaly"].strip().lower() == "true"
        score = float(row["anomaly_score"])

        actual_labels.append(actual)
        anomaly_scores.append(score)

print("=" * 75)
print("ISOLATION FOREST - VALIDATION THRESHOLD TUNING")
print("=" * 75)

print(f"Validation readings : {len(actual_labels)}")
print(f"Actual anomalies    : {sum(actual_labels)}")
print(f"Actual normal       : {len(actual_labels) - sum(actual_labels)}")

# --------------------------------------------------
# 3. Evaluate each threshold
# --------------------------------------------------

results = []

print("\nTHRESHOLD COMPARISON")
print("-" * 75)

print(
    f"{'Threshold':>10} "
    f"{'TN':>6} {'FP':>6} {'FN':>6} {'TP':>6} "
    f"{'Precision':>11} {'Recall':>9} {'F1':>9}"
)

for threshold in THRESHOLDS:

    predicted_labels = [
        score < threshold
        for score in anomaly_scores
    ]

    tn, fp, fn, tp = confusion_matrix(
        actual_labels,
        predicted_labels,
        labels=[False, True]
    ).ravel()

    precision = precision_score(
        actual_labels,
        predicted_labels,
        zero_division=0
    )

    recall = recall_score(
        actual_labels,
        predicted_labels,
        zero_division=0
    )

    f1 = f1_score(
        actual_labels,
        predicted_labels,
        zero_division=0
    )

    result = {
        "threshold": threshold,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
        "precision": precision,
        "recall": recall,
        "f1_score": f1
    }

    results.append(result)

    print(
        f"{threshold:>10.3f} "
        f"{tn:>6} {fp:>6} {fn:>6} {tp:>6} "
        f"{precision:>11.4f} {recall:>9.4f} {f1:>9.4f}"
    )

# --------------------------------------------------
# 4. Find the best threshold by F1-score
# --------------------------------------------------

best_result = max(
    results,
    key=lambda result: result["f1_score"]
)

print("\n" + "=" * 75)
print("BEST VALIDATION THRESHOLD")
print("=" * 75)

print(f"Threshold : {best_result['threshold']:.3f}")
print(f"TN        : {best_result['tn']}")
print(f"FP        : {best_result['fp']}")
print(f"FN        : {best_result['fn']}")
print(f"TP        : {best_result['tp']}")
print(f"Precision : {best_result['precision']:.4f}")
print(f"Recall    : {best_result['recall']:.4f}")
print(f"F1-score  : {best_result['f1_score']:.4f}")

# --------------------------------------------------
# 5. Save all threshold results
# --------------------------------------------------

fieldnames = [
    "threshold",
    "tn",
    "fp",
    "fn",
    "tp",
    "precision",
    "recall",
    "f1_score"
]

with open(OUTPUT_FILE, "w", newline="") as file:

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(results)

print(f"\nAll threshold results saved to: {OUTPUT_FILE}")
