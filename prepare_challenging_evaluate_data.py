
import csv

INPUT_FILE = "challenging_sensor_readings.csv"

TRAIN_FILE = "challenging_sensor_readings_train.csv"
TEST_FILE = "challenging_sensor_readings_test.csv"

# Read dataset
with open(INPUT_FILE, "r", newline="") as file:
    rows = list(csv.DictReader(file))

# Preserve chronological ordering
rows.sort(key=lambda row: (row["event_time"], int(row["id"])))

# Chronological 70/30 split
split_index = int(len(rows) * 0.70)

train_data = rows[:split_index]
test_data = rows[split_index:]

# Save both datasets
fieldnames = [
    "id",
    "sensor_id",
    "temperature",
    "event_time",
    "is_anomaly"
]

for filename, data in [
    (TRAIN_FILE, train_data),
    (TEST_FILE, test_data)
]:
    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

# Display statistics
def show_stats(name, data):
    anomalies = sum(row["is_anomaly"] == "True" for row in data)

    print(f"\n{name}")
    print("-" * 40)
    print(f"Total readings: {len(data)}")
    print(f"Normal readings: {len(data) - anomalies}")
    print(f"Anomalies: {anomalies}")
    print(f"Anomaly rate: {anomalies / len(data) * 100:.2f}%")
    print(f"First reading: {data[0]['event_time']}")
    print(f"Last reading: {data[-1]['event_time']}")


show_stats("TRAINING DATA", train_data)
show_stats("TESTING DATA", test_data)

print("\nFiles generated successfully.")
