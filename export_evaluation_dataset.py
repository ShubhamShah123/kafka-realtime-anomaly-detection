import csv
import os
import psycopg2

from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Connecting to PostgreSQL
conn = psycopg2.connect(
	host=os.getenv("DB_HOST", "localhost"),
	port=int(os.getenv("DB_PORT", "5433")),
	database=os.getenv("DB_NAME", "sensor_pipeline"),
	user=os.getenv("DB_USER", "sensor_user"),
	password=os.environ["DB_PASSWORD"],
)

output_file = Path(__file__).with_name('sensor_readings_evaluation.csv')

try:
	with conn.cursor() as cursor:
		cursor.execute("""
            SELECT id, sensor_id, temperature, event_time, is_anomaly
            FROM sensor_readings
            ORDER BY event_time ASC, id ASC;
        """)

		rows = cursor.fetchall()

		columns = ['id', 'sensor_id', 'temperature', 'event_time', 'is_anomaly']

		# Exporting Readings to CSV
		with open(output_file, 'w', newline="", encoding='utf-8') as file:
			writer = csv.writer(file)
			writer.writerow(columns)
			writer.writerows(rows)

		total = len(rows)
		anomalies = sum(1 for row in rows if row[4] is True)
		normal = total - anomalies
		
		print("Dataset exported successfully!")
		print(f"File: {output_file}")
		print(f"Total readings: {total}")
		print(f"Normal readings: {normal}")
		print(f"Anomalies: {anomalies}")
		print(f"Anomaly rate: {anomalies / total * 100:.2f}%")
except Exception as e:
	raise e
finally:
	conn.close()