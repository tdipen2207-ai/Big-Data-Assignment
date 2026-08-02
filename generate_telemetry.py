import csv
import random
import time

def generate_skewed_telemetry(filename="telemetry_skewed.csv", num_records=100000):
    models = ["Model_A", "Model_B", "Model_C"]
    
    with open(filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["timestamp", "vehicle_model", "engine_temp", "speed", "battery_efficiency"])
        
        for _ in range(num_records):
            # Introduce 1000x data skew: Model_A generates drastically more logs
            is_skewed = random.random() < 0.99 
            model = "Model_A" if is_skewed else random.choice(["Model_B", "Model_C"])
            
            timestamp = int(time.time() * 1000)
            engine_temp = round(random.uniform(180.0, 230.0), 2)
            speed = round(random.uniform(0.0, 75.0), 2)
            battery = round(random.uniform(80.0, 100.0), 2)
            
            writer.writerow([timestamp, model, engine_temp, speed, battery])

if __name__ == "__main__":
    generate_skewed_telemetry()
    print("Skewed telemetry data generated successfully.")