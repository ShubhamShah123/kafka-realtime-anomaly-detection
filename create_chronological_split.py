import pandas as pd

def display_statistics(name, data):
    total = len(data)
    anomalies = int(data["is_anomaly"].sum())
    normal = total - anomalies

    print(f"\n{name}")
    print("-" * 50)
    print(f"Total readings     : {total}")
    print(f"Normal readings    : {normal}")
    print(f"Anomalous readings : {anomalies}")
    print(f"Anomaly percentage: {anomalies / total * 100:.2f}%")
    print(f"First timestamp    : {data['event_time'].iloc[0]}")
    print(f"Last timestamp     : {data['event_time'].iloc[-1]}")

INPUT_FILE = "./challenging_sensor_readings.csv"

TRAIN_FILE = "./challenging_if_train.csv"
TEST_FILE = "./challenging_if_test.csv"
VALIDATION_FILE = "./challenging_if_validation.csv"

TRAIN_RATIO = 0.60
VALIDATION_RATIO = 0.20

df = pd.read_csv(INPUT_FILE)
df['event_time'] = pd.to_datetime(df["event_time"], utc=True)
df = df.sort_values('event_time').reset_index(drop=True)

total_rows = len(df)

train_end = int(total_rows * TRAIN_RATIO)
validation_end = int(total_rows * (TRAIN_RATIO + VALIDATION_RATIO))

train_df = df.iloc[:train_end].copy()
train_df.to_csv(TRAIN_FILE, index=False)
print("Created Train DF !")

validation_df = df.iloc[train_end:validation_end].copy()
validation_df.to_csv(VALIDATION_FILE, index=False)
print("Created Validation DF !")

test_df = df.iloc[validation_end:].copy()
test_df.to_csv(TEST_FILE, index=False)
print("Created Test DF !")

print("=" * 60)
print("CHRONOLOGICAL DATASET SPLIT")
print("=" * 60)

display_statistics("TRAINING (60%)", train_df)
display_statistics("VALIDATION (20%)", validation_df)
display_statistics("FINAL TEST (20%)", test_df)

# --------------------------------------------------
# Verify chronological separation
# --------------------------------------------------

assert train_df["event_time"].max() < validation_df["event_time"].min()
assert validation_df["event_time"].max() < test_df["event_time"].min()

assert len(train_df) + len(validation_df) + len(test_df) == total_rows

print("\n" + "=" * 60)
print("VERIFICATION")
print("=" * 60)
print("Chronological ordering : PASSED")
print("No overlapping periods : PASSED")
print("All readings preserved : PASSED")
print("\nThree CSV files created successfully.")