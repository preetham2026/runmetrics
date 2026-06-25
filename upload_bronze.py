import requests
import json
import os
import boto3
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("STRAVA_CLIENT_ID")
CLIENT_SECRET = os.getenv("STRAVA_CLIENT_SECRET")
REFRESH_TOKEN = os.getenv("STRAVA_REFRESH_TOKEN")
S3_BUCKET = os.getenv("S3_BUCKET")
AWS_REGION = os.getenv("AWS_REGION")

# AWS S3 client
s3 = boto3.client(
    "s3",
    region_name=AWS_REGION,
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
)

def get_access_token():
    response = requests.post(
        "https://www.strava.com/oauth/token",
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "refresh_token": REFRESH_TOKEN,
            "grant_type": "refresh_token"
        }
    )
    return response.json()["access_token"]

def get_activities(access_token):
    headers = {"Authorization": f"Bearer {access_token}"}
    activities = []
    page = 1
    while True:
        response = requests.get(
            "https://www.strava.com/api/v3/athlete/activities",
            headers=headers,
            params={"per_page": 50, "page": page}
        )
        data = response.json()
        if not data:
            break
        activities.extend(data)
        page += 1
    return activities

def upload_to_s3_bronze(activities):
    # Create timestamp for file name
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Full raw data — Bronze layer
    raw_key = f"bronze/strava/raw/{timestamp}_activities.json"
    s3.put_object(
        Bucket=S3_BUCKET,
        Key=raw_key,
        Body=json.dumps(activities, indent=2),
        ContentType="application/json"
    )
    print(f"✅ Raw data uploaded: s3://{S3_BUCKET}/{raw_key}")

    # Also save a clean summary — easier to read
    summary = []
    for act in activities:
        if act["type"] == "Run":
            summary.append({
                "id": act["id"],
                "name": act["name"],
                "date": act["start_date"][:10],
                "distance_miles": round(act["distance"] / 1609.34, 2),
                "duration_seconds": act["moving_time"],
                "duration_minutes": round(act["moving_time"] / 60, 1),
                "elevation_gain_ft": round(act.get("total_elevation_gain", 0) * 3.28084, 1),
                "avg_speed_mph": round(act.get("average_speed", 0) * 2.237, 2),
                "max_speed_mph": round(act.get("max_speed", 0) * 2.237, 2),
                "calories": act.get("calories", 0),
                "avg_heart_rate": act.get("average_heartrate", None),
                "max_heart_rate": act.get("max_heartrate", None),
                "kudos": act.get("kudos_count", 0),
                "city": act.get("location_city", ""),
                "state": act.get("location_state", ""),
                "gear_id": act.get("gear_id", ""),
                "map_summary": act.get("map", {}).get("summary_polyline", ""),
            })

    summary_key = f"bronze/strava/summary/{timestamp}_runs_summary.json"
    s3.put_object(
        Bucket=S3_BUCKET,
        Key=summary_key,
        Body=json.dumps(summary, indent=2),
        ContentType="application/json"
    )
    print(f"✅ Summary uploaded: s3://{S3_BUCKET}/{summary_key}")
    print(f"\n📊 Uploaded {len(summary)} runs to S3 Bronze layer!")
    
    return summary

# Run it!
print("🔑 Getting Strava access token...")
token = get_access_token()
print("✅ Token received!")

print("🏃 Pulling activities from Strava...")
activities = get_activities(token)
print(f"✅ Found {len(activities)} activities!")

print("☁️ Uploading to S3 Bronze layer...")
summary = upload_to_s3_bronze(activities)

print("\n📋 Your runs in Bronze layer:")
for run in summary:
    print(f"  {run['date']} | {run['distance_miles']} miles | {run['name']}")

print("\n🎉 Bronze layer complete!")
print(f"📁 Check your S3 bucket: {S3_BUCKET}")