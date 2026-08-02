# Data Dictionary: Telemetry Dataset

Dataset file: telemetry_skewed.csv

## Overview
- Number of records: 100,000
- File format: CSV
- Purpose: Simulated vehicle telemetry data for analysis of skewed data patterns

## Variable Description

| Variable Name | Description | Type | Example |
|---|---|---|---|
| timestamp | Unix timestamp in milliseconds indicating when the telemetry record was generated | Integer | 1785665798173 |
| vehicle_model | The vehicle model associated with the telemetry record | String | Model_A |
| engine_temp | Engine temperature recorded for the vehicle | Float | 201.02 |
| speed | Vehicle speed at the time of recording | Float | 21.39 |
| battery_efficiency | Battery efficiency percentage recorded for the vehicle | Float | 97.02 |

## Value Ranges

- engine_temp: approximately 180.00 to 230.00
- speed: approximately 0.00 to 75.00
- battery_efficiency: approximately 80.00 to 100.00

## Notes
- The dataset is intentionally skewed, with Model_A appearing much more frequently than Model_B and Model_C.
- The values were generated randomly within the defined ranges.
- This dataset is suitable for exploratory data analysis, anomaly detection, and visualization tasks.
