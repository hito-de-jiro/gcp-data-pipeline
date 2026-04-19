import os
from dotenv import load_dotenv
from datetime import datetime, UTC

import pandas as pd
import requests
from google.cloud import storage

load_dotenv()

BUCKET_NAME = os.getenv("BUCKET_NAME", "default-bucket")
SYMBOL = "BTCUSDT"

url = f"https://api.binance.com/api/v3/ticker/24hr?symbol={SYMBOL}"

rows = []
for _ in range(50):
    response = requests.get(url)
    data = response.json()

    rows.append({
        "symbol": data["symbol"],
        "price": float(data["lastPrice"]),
        "volume": float(data["volume"]),
        "timestamp": datetime.now(UTC)
    })

df = pd.DataFrame(rows)

now = datetime.now(UTC)
path = f"data/{now.year}/{now.month:02d}/{now.day:02d}/"
os.makedirs(path, exist_ok=True)

file_name = f"{path}crypto_{now.strftime('%Y%m%d')}.parquet"
df.to_parquet(file_name, index=False)

print(f"Saved locally: {file_name}")

client = storage.Client()
bucket = client.get_bucket(BUCKET_NAME)

blob = bucket.blob(file_name)
blob.upload_from_filename(file_name)

print(f"Uploaded to GCS: gs://{BUCKET_NAME}/{file_name}")
