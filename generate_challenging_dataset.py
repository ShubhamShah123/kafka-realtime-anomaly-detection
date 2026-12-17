import csv, random

SOURCE_FILE = "./sensor_readings_evaluation.csv"
OUTPUT_FILE = "./challenging_sensor_readings.csv"

ANOMALY_PROBABILITY = 0.05
RANDOM_SEED = 42

random.seed(RANDOM_SEED)

# Loading the dataset
with open(SOURCE_FILE, "r", newline="") as file:
	rows = list(csv.DictReader(file)) 

# in the chronological order
rows.sort(key=lambda row: (row["event_time"], int(row["id"])))

challenging_data = []

for row in rows:
	is_anomaly = random.random() < ANOMALY_PROBABILITY

	temperature = random.uniform(30, 40) if is_anomaly else random.uniform(20, 30)

	challenging_data.append({
		"id": row["id"],
		"sensor_id": row["sensor_id"],
		"temperature": round(temperature, 2),
		"event_time": row["event_time"],
		"is_anomaly": is_anomaly
	})

field_names = ["id", "sensor_id", "temperature", "event_time", "is_anomaly"]

with open(OUTPUT_FILE, "w", newline="") as file:
	writer = csv.DictWriter(file,fieldnames=field_names)
	writer.writeheader()
	writer.writerows(challenging_data)

# Display statistics
total = len(challenging_data)
anomalies = sum(row["is_anomaly"] for row in challenging_data)
normal = total - anomalies

print("=" * 55)
print("CHALLENGING DATASET GENERATED")
print("=" * 55)

print(f"Total readings : {total}")
print(f"Normal readings: {normal}")
print(f"Anomalies      : {anomalies}")
print(f"Anomaly rate   : {anomalies / total * 100:.2f}%")

print("\nTemperature configuration:")
print("Normal  : 20-30°C")
print("Anomaly : 30-40°C")

print(f"\nFile created: {OUTPUT_FILE}")