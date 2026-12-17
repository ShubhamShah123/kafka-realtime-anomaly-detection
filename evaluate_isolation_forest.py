import csv
from collections import defaultdict

from sklearn.ensemble import IsolationForest
from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score, classification_report

# TRAIN_FILE = "./sensor_readings_train.csv"
# TEST_FILE = "./sensor_readings_test.csv"
# OUTPUT_FILE = "./isolation_forest_predictions.csv"

TRAIN_FILE = "./challenging_sensor_readings_train.csv"
TEST_FILE = "./challenging_sensor_readings_test.csv"
OUTPUT_FILE = "./challenging_isolation_forest_predictions.csv"

CONTAMINATION = 0.05
RANDOM_STATE = 42

# Training Data
training_data = defaultdict(list)
with open(TRAIN_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        sensor_id = row['sensor_id']
        temperature = float(row['temperature'])

        # Using only temperature and not the ground truth
        training_data[sensor_id].append([temperature])

# Training 1 isolation forst per sensor
models = {}
for sensor_id, readings in training_data.items():
    model = IsolationForest(contamination=CONTAMINATION, random_state=RANDOM_STATE)
    model.fit(readings)
    models[sensor_id] = model

# Loading test data and making predictions.
actual_labels = []
predicted_labels = []
prediction_rows = []

with open(TEST_FILE, 'r', newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        sensor_id = row["sensor_id"]
        temperature = float(row['temperature'])
        actual = row['is_anomaly'].lower() == 'true'

        # Isoliation Forest returns
        # 1 -> Normal , -1 -> Anomaly
        model = models[sensor_id]
        prediction = model.predict([[temperature]])[0]
        anomaly_score = model.decision_function([[temperature]])[0]
        predicted = prediction == -1

        actual_labels.append(actual)
        predicted_labels.append(predicted)

        prediction_rows.append({
            "sensor_id": sensor_id,
            "temperature": temperature,
            "actual_anomaly": actual,
            "predicted_anomaly": predicted,
            "model_prediction": prediction,
            "id": row["id"],
            "anomaly_score": anomaly_score
        })

# Evaluation MAtrics:
tn, fp, fn, tp = confusion_matrix(actual_labels, predicted_labels, labels=[False, True]).ravel()

precision = precision_score(actual_labels, predicted_labels, zero_division=0)
recall = recall_score(actual_labels, predicted_labels, zero_division=0)
f1 = f1_score(actual_labels, predicted_labels, zero_division=0)

print("\n" + "=" * 60)
print("ISOLATION FOREST - EVALUATION RESULTS")
print("=" * 60)

print(f"Training readings : {sum(len(v) for v in training_data.values())}")
print(f"Testing readings  : {len(actual_labels)}")
print(f"Number of models  : {len(models)}")
print(f"Contamination     : {CONTAMINATION}")
print(f"Random state      : {RANDOM_STATE}")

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
# 6. Save predictions
# --------------------------------------------------

with open(OUTPUT_FILE, "w", newline="") as file:

    fieldnames = [
        "id",
        "sensor_id",
        "temperature",
        "actual_anomaly",
        "predicted_anomaly",
        "model_prediction",
        "anomaly_score"
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(prediction_rows)


print(f"\nPredictions saved to {OUTPUT_FILE}")
