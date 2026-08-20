import datetime
from models import MarketItem, SessionLocal
import pandas as pd
import requests


def run_etl_pipeline():
  print("🔄 Starting ETL Pipeline...")
  db = SessionLocal()

  # 1. EXTRACT: Fetch raw product data from an external REST API
  url = "https://dummyjson.com/products?limit=100"
  response = requests.get(url)

  if response.status_code != 200:
    print(f"❌ Extraction failed with status code {response.status_code}")
    db.close()
    return {"status": "failed", "records_processed": 0}

  raw_data = response.json().get("products", [])
  print(f"📥 Extracted {len(raw_data)} raw records.")

  # 2. TRANSFORM: Clean and reshape with Pandas
  df = pd.DataFrame(raw_data)

  # Select relevant attributes and standardize
  transformed_records = []
  for _, row in df.iterrows():
    # Basic data cleaning & validation
    price = float(row.get("price", 0.0))
    rating = float(row.get("rating", 0.0))
    stock = int(row.get("stock", 0))

    item_dict = {
        "external_id": str(row.get("id")),
        "title": str(row.get("title", "Unknown")).strip(),
        "category": str(row.get("category", "General")).lower(),
        "price_eur": round(price, 2),
        "rating": round(rating, 2),
        "stock_count": stock,
        "is_available": stock > 0,
        "last_updated": datetime.datetime.utcnow(),
    }
    transformed_records.append(item_dict)

  print(f"⚙️ Transformed {len(transformed_records)} records.")

  # 3. LOAD: Insert / Upsert into SQLite database
  records_loaded = 0
  for item_data in transformed_records:
    # Check if item already exists in the database
    existing_item = (
        db.query(MarketItem)
        .filter(MarketItem.external_id == item_data["external_id"])
        .first()
    )

    if existing_item:
      # Update existing record
      existing_item.title = item_data["title"]
      existing_item.category = item_data["category"]
      existing_item.price_eur = item_data["price_eur"]
      existing_item.rating = item_data["rating"]
      existing_item.stock_count = item_data["stock_count"]
      existing_item.is_available = item_data["is_available"]
      existing_item.last_updated = item_data["last_updated"]
    else:
      # Insert new record
      new_item = MarketItem(**item_data)
      db.add(new_item)

    records_loaded += 1

  db.commit()
  db.close()

  print(
      f"✅ ETL Pipeline complete! {records_loaded} records loaded into database."
  )
  return {"status": "success", "records_processed": records_loaded}


if __name__ == "__main__":
  run_etl_pipeline()