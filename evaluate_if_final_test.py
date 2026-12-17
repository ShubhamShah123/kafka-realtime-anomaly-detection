import csv

import matplotlib.pyplot as plt
from sklearn.metrics import (
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    classification_report
)

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

TRAIN_FILE = "./challenging_if_train.csv"
VALIDATION_FILE = "./challenging_if_validation.csv"
VALIDATION_PREDICTIONS = "./challenging_if_validation_predictions.csv"
TEST_FILE = "./challenging_if_test_predictions.csv"

OUTPUT_FILE = "./challenging_if_final_test_results.csv"

CHART_DIR = "./experiment2_charts"

THRESHOLD = -0.020

# --------------------------------------------------
# 2. Helper function to load CSV files
# --------------------------------------------------

def load_csv(file_path):
    with open(file_path, "r", newline="") as file:
        return list(csv.DictReader(file))


train_data = load_csv(TRAIN_FILE)
validation_data = load_csv(VALIDATION_FILE)
validation_predictions = load_csv(VALIDATION_PREDICTIONS)
test_data = load_csv(TEST_FILE)

# --------------------------------------------------
# 3. Generate final test predictions
# --------------------------------------------------

actual_labels = []
predicted_labels = []
result_rows = []

test_ids = []
test_scores = []
test_temperatures = []

for row in test_data:

    actual = row["actual_anomaly"].strip().lower() == "true"
    anomaly_score = float(row["anomaly_score"])
    temperature = float(row["temperature"])

    predicted = anomaly_score < THRESHOLD

    actual_labels.append(actual)
    predicted_labels.append(predicted)

    test_ids.append(int(row["id"]))
    test_scores.append(anomaly_score)
    test_temperatures.append(temperature)

    result_rows.append({
        "id": row["id"],
        "sensor_id": row["sensor_id"],
        "temperature": temperature,
        "actual_anomaly": actual,
        "predicted_anomaly": predicted,
        "anomaly_score": anomaly_score,
        "threshold": THRESHOLD
    })

# --------------------------------------------------
# 4. Calculate evaluation metrics
# --------------------------------------------------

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

# --------------------------------------------------
# 5. Display final evaluation results
# --------------------------------------------------

print("\n" + "=" * 65)
print("ISOLATION FOREST - FINAL TEST EVALUATION")
print("=" * 65)

print(f"Test readings : {len(actual_labels)}")
print(f"Threshold     : {THRESHOLD}")

print("\nCONFUSION MATRIX")
print("-" * 65)

print(f"True Negatives  (TN): {tn}")
print(f"False Positives (FP): {fp}")
print(f"False Negatives (FN): {fn}")
print(f"True Positives  (TP): {tp}")

print("\nEVALUATION METRICS")
print("-" * 65)

print(f"Precision: {precision:.4f}")
print(f"Recall   : {recall:.4f}")
print(f"F1-score : {f1:.4f}")

print("\nCLASSIFICATION REPORT")
print("-" * 65)

print(
    classification_report(
        actual_labels,
        predicted_labels,
        labels=[False, True],
        target_names=["Normal", "Anomaly"],
        zero_division=0
    )
)

# --------------------------------------------------
# 6. Save final predictions
# --------------------------------------------------

fieldnames = [
    "id",
    "sensor_id",
    "temperature",
    "actual_anomaly",
    "predicted_anomaly",
    "anomaly_score",
    "threshold"
]

with open(OUTPUT_FILE, "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(result_rows)

print(f"\nFinal test results saved to: {OUTPUT_FILE}")

# --------------------------------------------------
# 7. Visualization 1: Chronological dataset split
# --------------------------------------------------

train_count = len(train_data)
validation_count = len(validation_data)
test_count = len(test_data)

plt.figure(figsize=(12, 4))

plt.barh(
    ["Dataset"],
    [train_count],
    label=f"Training ({train_count})"
)

plt.barh(
    ["Dataset"],
    [validation_count],
    left=[train_count],
    label=f"Validation ({validation_count})"
)

plt.barh(
    ["Dataset"],
    [test_count],
    left=[train_count + validation_count],
    label=f"Final Test ({test_count})"
)

plt.xlabel("Reading position")
plt.title("Chronological Train / Validation / Test Split")
plt.legend()
plt.tight_layout()

plt.savefig(f"{CHART_DIR}/10_chronological_data_split.png",dpi=300)
plt.close()

# --------------------------------------------------
# 8. Visualization 2: Temperature distribution
# --------------------------------------------------

datasets = [
    ("Training", train_data),
    ("Validation", validation_data),
    ("Final Test", test_data)
]

for dataset_name, data in datasets:

    normal_temperatures = []
    anomaly_temperatures = []

    for row in data:

        temperature = float(row["temperature"])

        # Training and validation source files use is_anomaly.
        # Final test prediction file uses actual_anomaly.
        label = row.get("is_anomaly", row.get("actual_anomaly", "false"))
        actual = label.strip().lower() == "true"

        if actual:
            anomaly_temperatures.append(temperature)
        else:
            normal_temperatures.append(temperature)

    plt.figure(figsize=(10, 5))

    plt.hist(
        normal_temperatures,
        bins=30,
        alpha=0.6,
        label="Actual Normal"
    )

    plt.hist(
        anomaly_temperatures,
        bins=30,
        alpha=0.6,
        label="Actual Anomaly"
    )

    plt.xlabel("Temperature")
    plt.ylabel("Number of readings")
    plt.title(f"{dataset_name} - Temperature Distribution")
    plt.legend()
    plt.tight_layout()

    filename = dataset_name.lower().replace(" ", "_")

    plt.savefig(
        f"{CHART_DIR}/11_temperature_distribution_{filename}.png",
        dpi=300
    )
    plt.close()

# --------------------------------------------------
# 9. Visualization 3: Validation anomaly scores
# --------------------------------------------------

validation_normal_scores = []
validation_anomaly_scores = []

for row in validation_predictions:

    score = float(row["anomaly_score"])
    actual = row["actual_anomaly"].strip().lower() == "true"

    if actual:
        validation_anomaly_scores.append(score)
    else:
        validation_normal_scores.append(score)

plt.figure(figsize=(10, 5))

plt.hist(
    validation_normal_scores,
    bins=30,
    alpha=0.6,
    label="Actual Normal"
)

plt.hist(
    validation_anomaly_scores,
    bins=30,
    alpha=0.6,
    label="Actual Anomaly"
)

plt.axvline(
    THRESHOLD,
    linestyle="--",
    label=f"Selected Threshold ({THRESHOLD})"
)

plt.xlabel("Isolation Forest Anomaly Score")
plt.ylabel("Number of readings")
plt.title("Validation Anomaly Score Distribution")
plt.legend()
plt.tight_layout()

plt.savefig(
    f"{CHART_DIR}/12_validation_anomaly_scores.png",
    dpi=300
)
plt.close()

# --------------------------------------------------
# 10. Visualization 4: Final test anomaly scores
# --------------------------------------------------

normal_ids = []
normal_scores = []

anomaly_ids = []
anomaly_scores = []

for i in range(len(test_ids)):

    if actual_labels[i]:
        anomaly_ids.append(test_ids[i])
        anomaly_scores.append(test_scores[i])
    else:
        normal_ids.append(test_ids[i])
        normal_scores.append(test_scores[i])

plt.figure(figsize=(12, 5))

plt.scatter(
    normal_ids,
    normal_scores,
    label="Actual Normal",
    alpha=0.7,
    marker="o"
)

plt.scatter(
    anomaly_ids,
    anomaly_scores,
    label="Actual Anomaly",
    alpha=0.8,
    marker="x"
)

plt.axhline(
    THRESHOLD,
    linestyle="--",
    label=f"Threshold ({THRESHOLD})"
)

plt.xlabel("Reading ID")
plt.ylabel("Isolation Forest Anomaly Score")
plt.title("Final Test - Actual Labels vs Anomaly Scores")
plt.legend()
plt.tight_layout()

plt.savefig(
    f"{CHART_DIR}/13_final_test_anomaly_scores.png",
    dpi=300
)
plt.close()

# --------------------------------------------------
# 11. Visualization 5: Final test confusion matrix
# --------------------------------------------------

cm = [[tn, fp], [fn, tp]]

plt.figure(figsize=(7, 6))

plt.imshow(cm, interpolation="nearest")
plt.title("Final Test - Confusion Matrix")
plt.colorbar()

plt.xticks([0, 1], ["Normal", "Anomaly"])
plt.yticks([0, 1], ["Normal", "Anomaly"])

plt.xlabel("Predicted Label")
plt.ylabel("Actual Label")

for i in range(2):
    for j in range(2):
        plt.text(
            j,
            i,
            str(cm[i][j]),
            ha="center",
            va="center",
            fontsize=14
        )

plt.tight_layout()

plt.savefig(
    f"{CHART_DIR}/14_final_test_confusion_matrix.png",
    dpi=300
)
plt.close()

# --------------------------------------------------
# 12. Summary
# --------------------------------------------------

print("\n" + "=" * 65)
print("VISUALIZATION COMPLETED")
print("=" * 65)

print(f"Charts saved in: {CHART_DIR}")
print("\nFinal evaluation and visualization completed successfully.")
