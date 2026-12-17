
import csv

PREDICTIONS_FILE = "./challenging_isolation_forest_predictions.csv"

# An observation is classified as anomalous when:
# anomaly_score < threshold

THRESHOLDS = [
    -0.04,
    -0.03,
    -0.02,
    -0.015,
    -0.01,
    -0.005,
    0.0,
    0.005,
    0.01,
    0.015,
    0.02,
    0.03,
    0.04,
    0.05,
    0.06
]

with open(PREDICTIONS_FILE, "r", newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

print("\n" + "=" * 100)
print("ISOLATION FOREST - DECISION THRESHOLD EXPERIMENT")
print("=" * 100)

print(
    f"{'Threshold':>10} | {'TN':>5} | {'FP':>5} | "
    f"{'FN':>5} | {'TP':>5} | {'Precision':>10} | "
    f"{'Recall':>8} | {'F1':>8}"
)
print("-" * 100)

results = []

for threshold in THRESHOLDS:
    tn = fp = fn = tp = 0

    for row in rows:
        actual = row["actual_anomaly"].lower() == "true"
        score = float(row["anomaly_score"])

        predicted = score < threshold

        if actual and predicted:
            tp += 1
        elif actual and not predicted:
            fn += 1
        elif not actual and predicted:
            fp += 1
        else:
            tn += 1

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    results.append({
        "threshold": threshold,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
        "precision": precision,
        "recall": recall,
        "f1": f1
    })

    print(
        f"{threshold:10.3f} | {tn:5d} | {fp:5d} | "
        f"{fn:5d} | {tp:5d} | {precision:10.4f} | "
        f"{recall:8.4f} | {f1:8.4f}"
    )

best = max(results, key=lambda result: result["f1"])

print("\n" + "=" * 100)
print("BEST F1 THRESHOLD IN THIS SEARCH")
print("=" * 100)
print(f"Threshold : {best['threshold']:.3f}")
print(f"Precision : {best['precision']:.4f}")
print(f"Recall    : {best['recall']:.4f}")
print(f"F1 Score  : {best['f1']:.4f}")
print(f"TN        : {best['tn']}")
print(f"FP        : {best['fp']}")
print(f"FN        : {best['fn']}")
print(f"TP        : {best['tp']}")
