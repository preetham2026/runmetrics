import pandas as pd
import json
import os
import boto3
from dotenv import load_dotenv

load_dotenv()

s3 = boto3.client(
    "s3",
    region_name=os.getenv("AWS_REGION"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
)

# List bronze files to find latest
response = s3.list_objects_v2(
    Bucket=os.getenv("S3_BUCKET"),
    Prefix="bronze/strava/summary/"
)
files = response.get("Contents", [])
latest = sorted(files, key=lambda x: x["LastModified"], reverse=True)[0]
print(f"Reading: {latest['Key']}")

# Read from S3
obj = s3.get_object(Bucket=os.getenv("S3_BUCKET"), Key=latest["Key"])
data = json.loads(obj["Body"].read())
df = pd.DataFrame(data)

# Transform
df["date"] = pd.to_datetime(df["date"])
df["pace_min_per_mile"] = (df["duration_minutes"] / df["distance_miles"]).round(2)
df["day_of_week"] = df["date"].dt.day_name()
df["week_number"] = df["date"].dt.isocalendar().week.astype(int)
df["month"] = df["date"].dt.month_name()
df["cumulative_miles"] = df["distance_miles"].cumsum().round(2)
df["is_longest_run"] = df["distance_miles"] == df["distance_miles"].max()

def categorize_run(miles):
    if miles < 5:
        return "Short Run"
    elif miles < 8:
        return "Medium Run"
    else:
        return "Long Run"

def format_pace(pace):
    minutes = int(pace)
    seconds = int((pace - minutes) * 60)
    return f"{minutes}:{seconds:02d}"

df["run_category"] = df["distance_miles"].apply(categorize_run)
df["pace_formatted"] = df["pace_min_per_mile"].apply(format_pace)

# Save locally
os.makedirs("data", exist_ok=True)
df.to_csv("data/silver_runs.csv", index=False)
print("✅ Silver CSV saved to data/silver_runs.csv!")
print("\n📊 Your cleaned runs:")
print(df[["date", "name", "distance_miles", "pace_formatted", "run_category", "cumulative_miles"]].to_string(index=False))