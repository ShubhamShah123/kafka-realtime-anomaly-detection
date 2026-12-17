import csv
from pathlib import Path

BASE_DIR = Path(__file__).parent
input_file = BASE_DIR / "sensor_readings_evaluation.csv"
train_file = BASE_DIR / "sensor_readings_train.csv"
test_file = BASE_DIR / "sensor_readings_test.csv"

# Helper functions
def save_dataset(filename, dataset):
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(dataset)

def show_stats(name, dataset):
    total = len(dataset)
    anomalies = sum(
        row['is_anomaly'].strip().lower() == 'true'
        for row in dataset
    )
    normal = total - anomalies
    print(f"\n{name}")
    print("-" * 40)
    print(f"Total readings : {total}")
    print(f"Normal readings: {normal}")
    print(f"Anomalies      : {anomalies}")
    print(f"Anomaly rate   : {anomalies / total * 100:.2f}%")
    print(f"First reading  : {dataset[0]['event_time']}")
    print(f"Last reading   : {dataset[-1]['event_time']}")

print("File Paths: ")
print(f"Base: {BASE_DIR}\nInput: {input_file}")
print(f"Train: {train_file}\nTest: {test_file}")

with open(input_file, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    columns = reader.fieldnames
    rows = list(reader)

if not rows:
    raise ValueError("The evaluation dataset is empty.")

# Sorting chronologically.
rows.sort(key=lambda row: (row['event_time'], int(row['id'])))

# Splitting 70/30
split_index = int(len(rows) * 0.70)

train_rows = rows[:split_index]
test_rows = rows[split_index:]

save_dataset(train_file, train_rows)
save_dataset(test_file, test_rows)

# Display Results
print("="*40)
print('Chronological Dataset Split')
print("="*40)


print(f"Total readings : {len(rows)}")
print(f"Training rows  : {len(train_rows)}")
print(f"Testing rows   : {len(test_rows)}")

show_stats("TRAINING DATA", train_rows)
show_stats("TESTING DATA", test_rows)

print("\nFiles created successfully:")
print(train_file)
print(test_file)