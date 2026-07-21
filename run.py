import argparse
import json
import logging
import time
import yaml
import pandas as pd
import numpy as np
import pathlib
import yaml


parser = argparse.ArgumentParser()

parser.add_argument("--input", required=True)
parser.add_argument("--config", required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--log-file", required=True)

args = parser.parse_args()

with open(args.config, "r") as file:
    config = yaml.safe_load(file)

with open(args.config, "r") as file:
    config = yaml.safe_load(file)

print("Configuration Loaded Successfully!")
print(config)

required_keys = ["seed", "window", "version"]

for key in required_keys:
    if key not in config:
        raise KeyError(f"Missing required configuration key: {key}")
print("All required configuration keys are present.")

if config["window"] <= 0:
    raise ValueError("Window size must be a greater than zero.")

np.random.seed(config["seed"])
print(f"Random seed set to: {config['seed']}")

import pandas as pd

# Read the file as one column
df = pd.read_csv(args.input, header=None, names=["raw"])

# Read the malformed CSV as a single column
df = pd.read_csv(args.input, header=None, names=["raw"], dtype=str)

# Remove surrounding quotes
df["raw"] = df["raw"].str.strip('"')

# Split each row on commas
df = df["raw"].str.split(",", expand=True)

# Set column names from the first row
df.columns = df.iloc[0]

# Remove the header row
df = df.iloc[1:].reset_index(drop=True)

print(df.columns)

print(df.columns)
print(df.head())


#check if the dataframe is empty
if df.empty:
    raise ValueError("The input data file is empty.")

#check if the required columns are present in the dataframe
if "close" not in df.columns:
    raise KeyError("The required column 'close' is missing from the input data file.")

print ("Dataset validation successful !")

rows_processed = len(df)
print(f"Number of rows processed: {rows_processed}")

df["close"] = pd.to_numeric(df["close"], errors="coerce")
print(df["close"].isnull().sum())

df["rolling_mean"] = df["close"].rolling(window=config["window"]).mean()
print(df[["close", "rolling_mean"]].head(10))

df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)
print(df[["close", "rolling_mean", "signal"]].head(10)) 

rows_processed = len(df)
print("Rows Proccessed:", {rows_processed})

signal_rate = df["signal"].mean()
print("Signal Rate:", {signal_rate})

start_time = time.time()
latency_ms = int((time.time() - start_time) * 1000)
print("Latency (ms):", {latency_ms})

metrics = {
    "version": config["version"],
    "rows_processed": rows_processed,
    "metric": "signal_rate",
    "value": round(signal_rate, 4),
    "latency_ms": latency_ms,
    "seed": config["seed"],
    "status": "success"
}
print(metrics)

import json

with open(args.output, "w") as file:
    json.dump(metrics, file, indent=4)

print("metrics.json created successfully!")

logging.basicConfig(
    filename=args.log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("Program started.")
logging.info("Configuration loaded successfully.")
logging.info(f"Rows processed: {rows_processed}")
logging.info("Rolling mean calculated.")
logging.info("Signal generated.")
logging.info(f"Signal Rate: {signal_rate}")
logging.info("metrics.json written successfully.")
logging.info("Program completed successfully.")





