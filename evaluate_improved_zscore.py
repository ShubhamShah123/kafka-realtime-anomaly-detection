import csv
import math
from collections import defaultdict

from sklearn.metrics import (
	confusion_matrix,
	precision_score,
	recall_score,
	f1_score,
	classification_report,
)

def load_data(filename):
	with open(filename, "r", newline="", encoding="utf-8") as file:
		return list(csv.DictReader(file))


# train_data = load_data("sensor_readings_train.csv")
# test_data = load_data("sensor_readings_test.csv")

train_data = load_data("./challenging_sensor_readings_train.csv")
test_data = load_data("./challenging_sensor_readings_test.csv")

# output_file = "./zscore_predictions.csv"
output_file = "./challenging_improved_zscore_predictions.csv"

# Maintain separate history for each sensor
sensor_stats = defaultdict(lambda: {
	"readings": [],
	"count": 0
})

# Initialize history using training data
for reading in train_data:
	sensor_id = reading["sensor_id"]
	temperature = float(reading["temperature"])

	stats = sensor_stats[sensor_id]
	stats["readings"].append(temperature)
	stats["count"] += 1


y_true = []
y_pred = []
results = []

# Evaluate test data chronologically
for reading in test_data:
	sensor_id = reading["sensor_id"]
	temperature = float(reading["temperature"])
	actual_label = reading["is_anomaly"].strip().lower() == "true"

	stats = sensor_stats[sensor_id]

	# Calculate baseline using PREVIOUS readings only
	if stats["count"] >= 4:

		history = stats["readings"]

		mean = sum(history) / len(history)

		variance = sum(
			(x - mean) ** 2 for x in history
		) / len(history)

		std_dev = math.sqrt(variance) if variance > 0 else 0.01

		z_score = abs(temperature - mean) / std_dev

		predicted_label = z_score > 2.0

	else:
		z_score = None
		predicted_label = False

	# Append current reading AFTER prediction
	stats["readings"].append(temperature)
	stats["count"] += 1

	y_true.append(actual_label)
	y_pred.append(predicted_label)

	results.append({
		"id": reading["id"],
		"sensor_id": sensor_id,
		"temperature": temperature,
		"actual": actual_label,
		"predicted": predicted_label,
		"z_score": z_score,
	})


# Calculate metrics
precision = precision_score(y_true, y_pred, zero_division=0)
recall = recall_score(y_true, y_pred, zero_division=0)
f1 = f1_score(y_true, y_pred, zero_division=0)

tn, fp, fn, tp = confusion_matrix(
	y_true,
	y_pred,
	labels=[False, True]
).ravel()


# Display results
print("=" * 60)
print("IMPROVED Z-SCORE DETECTOR - EVALUATION RESULTS")
print("=" * 60)

print(f"Training readings : {len(train_data)}")
print(f"Testing readings  : {len(test_data)}")
print("Threshold         : 2.0")
print("Evaluation method : Previous readings only")

print("\nCONFUSION MATRIX")
print("-" * 60)
print(f"True Negatives  (TN): {tn}")
print(f"False Positives (FP): {fp}")
print(f"False Negatives (FN): {fn}")
print(f"True Positives  (TP): {tp}")

print("\nEVALUATION METRICS")
print("-" * 60)
print(f"Precision: {precision:.4f}")
print(f"Recall   : {recall:.4f}")
print(f"F1-score : {f1:.4f}")

print("\nCLASSIFICATION REPORT")
print("-" * 60)
print(classification_report(
	y_true,
	y_pred,
	target_names=["Normal", "Anomaly"],
	zero_division=0
))

# Save predictions
with open(output_file, "w", newline="", encoding="utf-8") as file:
	fieldnames = [
		"id",
		"sensor_id",
		"temperature",
		"actual",
		"predicted",
		"z_score",
	]

	writer = csv.DictWriter(file, fieldnames=fieldnames)
	writer.writeheader()
	writer.writerows(results)

print(f"\nPredictions saved to {output_file}")
