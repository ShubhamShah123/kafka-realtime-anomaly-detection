
import csv
import os
from collections import defaultdict

import matplotlib.pyplot as plt


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

TRAINING_FILE = "./challenging_sensor_readings_train.csv"

ISOLATION_FOREST_FILE = "./challenging_isolation_forest_predictions.csv"

CHART_DIR = "./experiment2_charts"

CHART_PATH = os.path.join(CHART_DIR,"07_training_distribution_analysis.png")

SENSORS = [
	"sensor-1",
	"sensor-2",
	"sensor-3",
	"sensor-4",
	"sensor-5",
]


# --------------------------------------------------
# LOAD TRAINING DATA
# --------------------------------------------------

def load_training_data(filename):

	sensor_data = defaultdict(
		lambda: {
			"normal": [],
			"anomaly": [],
		}
	)

	with open(filename, "r", newline="", encoding="utf-8") as file:

		reader = csv.DictReader(file)

		for row in reader:

			sensor_id = row["sensor_id"]
			temperature = float(row["temperature"])

			actual = (
				row["is_anomaly"].lower() == "true"
			)

			if actual:
				sensor_data[sensor_id]["anomaly"].append(
					temperature
				)
			else:
				sensor_data[sensor_id]["normal"].append(
					temperature
				)

	return sensor_data


# --------------------------------------------------
# LOAD ISOLATION FOREST FALSE POSITIVES
# --------------------------------------------------

def load_false_positives(filename):

	sensor_data = defaultdict(list)

	with open(filename, "r", newline="", encoding="utf-8") as file:

		reader = csv.DictReader(file)

		for row in reader:

			actual = (
				row["actual_anomaly"].lower() == "true"
			)

			predicted = (
				row["predicted_anomaly"].lower() == "true"
			)

			if not actual and predicted:

				sensor_data[row["sensor_id"]].append(
					float(row["temperature"])
				)

	return sensor_data


def analyze_temperature_frequency(normal_temperatures):
    bins = [
        (20.0, 20.5),
        (20.5, 21.0),
        (21.0, 22.0),
        (22.0, 24.0),
        (24.0, 26.0),
        (26.0, 28.0),
        (28.0, 30.0)
    ]

    total = len(normal_temperatures)

    for lower, upper in bins:
        count = sum(
            1 for temp in normal_temperatures
            if lower <= temp < upper
        )

        percentage = (count / total) * 100 if total else 0

        print(
            f"{lower:4.1f} - {upper:4.1f}°C"
            f" | {count:4d} readings"
            f" | {percentage:6.2f}%"
        )

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

training_data = load_training_data(TRAINING_FILE)

false_positives = load_false_positives(
	ISOLATION_FOREST_FILE
)


# --------------------------------------------------
# PRINT DISTRIBUTION SUMMARY
# --------------------------------------------------

print("\n" + "=" * 75)
print("TRAINING TEMPERATURE DISTRIBUTION ANALYSIS")
print("=" * 75)

for sensor in SENSORS:

	normal = training_data[sensor]["normal"]
	anomaly = training_data[sensor]["anomaly"]
	fp = false_positives[sensor]

	print(f"\n{sensor}")
	print("-" * 55)

	print(f"Normal training readings   : {len(normal)}")
	print(f"Anomalous training readings: {len(anomaly)}")
	print(f"False positives            : {len(fp)}")

	if normal:
		print(
			f"Normal temperature range   : "
			f"{min(normal):.2f} - {max(normal):.2f}°C"
		)

		print(
			f"Normal temperature mean    : "
			f"{sum(normal) / len(normal):.2f}°C"
		)

	if anomaly:
		print(
			f"Anomaly temperature range  : "
			f"{min(anomaly):.2f} - {max(anomaly):.2f}°C"
		)

	if fp:
		print(
			f"False positive range       : "
			f"{min(fp):.2f} - {max(fp):.2f}°C"
		)

	print("\nNormal Temperature Frequency Distribution")
	print("-" * 65)

	analyze_temperature_frequency(normal)


# --------------------------------------------------
# VISUALIZATION
# --------------------------------------------------

os.makedirs(CHART_DIR, exist_ok=True)

fig, axes = plt.subplots(
	2,
	3,
	figsize=(18, 11)
)

axes = axes.flatten()

for index, sensor in enumerate(SENSORS):

	ax = axes[index]

	normal = training_data[sensor]["normal"]
	anomaly = training_data[sensor]["anomaly"]
	fp = false_positives[sensor]

	# Normal training distribution
	ax.hist(
		normal,
		bins=25,
		alpha=0.6,
		label="Normal Training",
		density=True
	)

	# Anomalous training distribution
	ax.hist(
		anomaly,
		bins=25,
		alpha=0.6,
		label="Anomalous Training",
		density=True
	)

	# False-positive temperature markers
	for temperature in fp:

		ax.axvline(
			temperature,
			linestyle="--",
			alpha=0.7
		)

	# Expected normal temperature range
	ax.axvspan(
		20,
		30,
		alpha=0.08,
		label="Expected Normal Range (20–30°C)"
	)

	ax.set_title(
		f"{sensor}\n"
		f"Normal: {len(normal)} | "
		f"Anomalies: {len(anomaly)} | "
		f"False Positives: {len(fp)}"
	)

	ax.set_xlabel("Temperature (°C)")
	ax.set_ylabel("Density")

	ax.legend(fontsize=8)


# Remove unused sixth subplot
fig.delaxes(axes[5])

fig.suptitle(
	"Training Temperature Distribution vs Isolation Forest False Positives",
	fontsize=15
)

plt.tight_layout()

plt.savefig(
	CHART_PATH,
	dpi=300,
	bbox_inches="tight"
)


print("\n" + "=" * 75)
print(f"Chart saved: {CHART_PATH}")
print("=" * 75)
