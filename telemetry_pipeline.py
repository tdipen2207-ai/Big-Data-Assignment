import csv
import os
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def process_telemetry(input_path="telemetry_skewed.csv", output_path="./output/telemetry_summary.csv"):
    """Process telemetry data using PySpark DataFrame operations."""

    # Step 1: Configure the Spark environment for this local Windows setup
    spark_home = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".venv", "Lib", "site-packages", "pyspark")
    os.environ["SPARK_HOME"] = spark_home
    os.environ["PYSPARK_PYTHON"] = sys.executable

    # Step 2: Create a Spark session
    spark = (
        SparkSession.builder
        .appName("GlobalTelemetryPlatform")
        .master("local[2]")
        .config("spark.sql.shuffle.partitions", "50")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.local.dir", "./spark-tmp")
        .config("spark.sql.catalogImplementation", "hive")
        .getOrCreate()
    )

    # Step 3: Set checkpoint directory for Spark fault tolerance support
    spark.sparkContext.setCheckpointDir("/tmp/spark_checkpoints")

    # Step 4: Load the CSV file into a DataFrame
    df = (
        spark.read.option("header", True)
        .option("inferSchema", True)
        .csv(input_path)
    )

    # Step 5: Select and cast columns to the correct data types
    df = (
        df.select(
            F.col("timestamp").cast("long").alias("timestamp"),
            F.col("vehicle_model"),
            F.col("engine_temp").cast("double").alias("engine_temp"),
            F.col("speed").cast("double").alias("speed"),
            F.col("battery_efficiency").cast("double").alias("battery_efficiency"),
        )
    )

    # Step 6: Apply salting to reduce data skew for the vehicle model key
    num_salt_buckets = 10
    salted_df = (
        df.withColumn("salt", F.floor(F.rand(seed=42) * num_salt_buckets).cast("int"))
        .withColumn("salted_model", F.concat(F.col("vehicle_model"), F.lit("_"), F.col("salt")))
    )

    # Step 7: Aggregate engine temperature by salted model and then by original model
    aggregated_df = (
        salted_df.groupBy("salted_model")
        .agg(
            F.sum("engine_temp").alias("total_temp"),
            F.count("engine_temp").alias("record_count"),
        )
        .withColumn("vehicle_model", F.regexp_extract(F.col("salted_model"), r"^(.*)_[0-9]+$", 1))
        .groupBy("vehicle_model")
        .agg(
            F.sum("total_temp").alias("total_temp"),
            F.sum("record_count").alias("record_count"),
        )
        .withColumn("avg_engine_temp", F.round(F.col("total_temp") / F.col("record_count"), 2))
        .select("vehicle_model", "avg_engine_temp")
        .orderBy("vehicle_model")
    )

    # Step 8: Cache the aggregated result and trigger an action
    aggregated_df.cache()
    results = aggregated_df.collect()

    # Step 9: Print the final output to the console
    print("\n--- Average Engine Temperature per Vehicle Model ---")
    for row in results:
        print(f"Model: {row['vehicle_model']} | Avg Temp: {row['avg_engine_temp']}°F")

    # Step 10: Write the results to a CSV file for reporting
    with open(output_path, "w", newline="", encoding="utf-8") as output_file:
        writer = csv.writer(output_file)
        writer.writerow(["vehicle_model", "avg_engine_temp"])
        for row in results:
            writer.writerow([row["vehicle_model"], row["avg_engine_temp"]])

    print(f"\nResults written to {output_path}")

    # Step 11: Stop the Spark session
    spark.stop()


if __name__ == "__main__":
    process_telemetry()