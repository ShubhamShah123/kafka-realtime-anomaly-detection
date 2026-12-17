import csv

FILES = {
    "ZSCORE": "./challenging_zscore_predictions.csv",
    "IMPROVED_ZSCORE": "./challenging_improved_zscore_predictions.csv",
    "ISOLATION_FOREST": "./challenging_isolation_forest_predictions.csv"
}

def load_predictions(filename, detector):
    predictions = {}
    with open(filename, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if "id" not in row:
                raise ValueError(f"{filename} has no ID column")

            predictions[row["id"]] = row
    return predictions

all_predictions = {detector: load_predictions(filename, detector) for detector, filename in FILES.items()}

reference_ids = set(all_predictions["ZSCORE"])

for detector, predictions in all_predictions.items():
    if set(predictions) != reference_ids:
        raise ValueError(f"Reading IDs do not match {detector}")

missed = {detector: [] for detector in FILES}

for reading_id in reference_ids:
    zscore_row = all_predictions["ZSCORE"][reading_id]
    actual = zscore_row["actual"].strip().lower() == "true"

    if not actual: continue
    for det, pred in all_predictions.items():
        row = pred[reading_id]
        predicted = (row["predicted"].strip().lower() == "true" if det != "ISOLATION_FOREST" else row["predicted_anomaly"].strip().lower() == "true")
        if not predicted: missed[det].append(reading_id)

# Display missed anomaly counts
print("=" * 65)
print("MISSED ANOMALY COMPARISON")
print("=" * 65)

for detector, missed_ids in missed.items():
    print(f"{detector:20}: {len(missed_ids)} missed anomalies")


# Show readings missed by each detector
print("\nMISSED ANOMALY DETAILS")
print("-" * 65)

for detector, missed_ids in missed.items():
    print(f"\n{detector.upper()}")

    for reading_id in sorted(missed_ids, key=int):
        row = all_predictions[detector][reading_id]

        print(
            f"ID: {reading_id}, "
            f"Sensor: {row['sensor_id']}, "
            f"Temperature: {row['temperature']}"
        )


# Compare overlap between detectors
print("\nOVERLAP OF MISSED ANOMALIES")
print("-" * 65)

zscore_missed = set(missed["ZSCORE"])
improved_missed = set(missed["IMPROVED_ZSCORE"])
if_missed = set(missed["ISOLATION_FOREST"])

print("Original Z-score AND Improved Z-score:",
      len(zscore_missed & improved_missed))

print("Z-score AND Isolation Forest:",
      len(zscore_missed & if_missed))

print("All three detectors:",
      len(zscore_missed & improved_missed & if_missed))
