
import csv
from collections import defaultdict

from sklearn.ensemble import IsolationForest

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

TRAIN_FILE = "./challenging_if_train.csv"
VALIDATION_FILE = "./challenging_if_validation.csv"
TEST_FILE = "./challenging_if_test.csv"

VALIDATION_OUTPUT = "./challenging_if_validation_predictions.csv"
TEST_OUTPUT = "./challenging_if_test_predictions.csv"

CONTAMINATION = 0.05
RANDOM_STATE = 42

# --------------------------------------------------
# 2. Load training data
# --------------------------------------------------

training_data = defaultdict(list)

with open(TRAIN_FILE, "r", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        sensor_id = row["sensor_id"]
        temperature = float(row["temperature"])

        # Ground-truth labels are deliberately not used.
        training_data[sensor_id].append([temperature])

print("=" * 60)
print("ISOLATION FOREST - CHRONOLOGICAL TRAINING")
print("=" * 60)

print(f"Training readings : {sum(len(v) for v in training_data.values())}")
print(f"Number of sensors : {len(training_data)}")
print(f"Contamination     : {CONTAMINATION}")
print(f"Random state      : {RANDOM_STATE}")

# --------------------------------------------------
# 3. Train one model per sensor
# --------------------------------------------------

models = {}

for sensor_id, readings in training_data.items():

    model = IsolationForest(
        contamination=CONTAMINATION,
        random_state=RANDOM_STATE
    )

    model.fit(readings)

    models[sensor_id] = model

    print(f"{sensor_id}: trained on {len(readings)} readings")

print("\nAll sensor models trained successfully.")

# --------------------------------------------------
# 4. Generate predictions and anomaly scores
# --------------------------------------------------

def generate_predictions(input_file, output_file, dataset_name):

    prediction_rows = []

    with open(input_file, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:

            sensor_id = row["sensor_id"]
            temperature = float(row["temperature"])

            # Actual label is used only for later evaluation.
            actual = row["is_anomaly"].strip().lower() == "true"

            model = models[sensor_id]

            # 1 = Normal, -1 = Anomaly
            model_prediction = model.predict([[temperature]])[0]

            # Positive = normal side, negative = anomaly side.
            anomaly_score = model.decision_function([[temperature]])[0]

            predicted = model_prediction == -1

            prediction_rows.append({
                "id": row["id"],
                "sensor_id": sensor_id,
                "temperature": temperature,
                "actual_anomaly": actual,
                "predicted_anomaly": predicted,
                "model_prediction": model_prediction,
                "anomaly_score": anomaly_score
            })

    # Save predictions
    fieldnames = [
        "id",
        "sensor_id",
        "temperature",
        "actual_anomaly",
        "predicted_anomaly",
        "model_prediction",
        "anomaly_score"
    ]

    with open(output_file, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(prediction_rows)

    print(f"\n{dataset_name}")
    print("-" * 60)
    print(f"Readings processed : {len(prediction_rows)}")
    print(f"Predictions saved  : {output_file}")

    return len(prediction_rows)


# --------------------------------------------------
# 5. Generate validation predictions
# --------------------------------------------------

validation_count = generate_predictions(
    VALIDATION_FILE,
    VALIDATION_OUTPUT,
    "VALIDATION PREDICTIONS"
)

# --------------------------------------------------
# 6. Generate final-test predictions
# --------------------------------------------------

test_count = generate_predictions(
    TEST_FILE,
    TEST_OUTPUT,
    "FINAL TEST PREDICTIONS"
)

# --------------------------------------------------
# 7. Summary
# --------------------------------------------------

print("\n" + "=" * 60)
print("CHRONOLOGICAL ISOLATION FOREST SUMMARY")
print("=" * 60)

print(f"Models trained      : {len(models)}")
print(f"Training readings   : {sum(len(v) for v in training_data.values())}")
print(f"Validation readings : {validation_count}")
print(f"Final test readings : {test_count}")

print("\nGenerated files:")
print(f"1. {VALIDATION_OUTPUT}")
print(f"2. {TEST_OUTPUT}")

print("\nTraining and prediction completed successfully.")
