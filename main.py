from fastapi import BackgroundTasks, Depends, FastAPI
from models import MarketItem, SessionLocal
import pandas as pd
from pipeline import run_etl_pipeline
from sqlalchemy.orm import Session

app = FastAPI(title="Automated Market ETL & Analytics Engine")


def get_db():
  db = SessionLocal()
  try:
    yield db
  finally:
    db.close()


@app.get("/analytics/summary")
def get_market_summary(db: Session = Depends(get_db)):
  items = db.query(MarketItem).all()
  if not items:
    return {"message": "Database is empty. Please run ETL pipeline first."}

  # Load database query directly into Pandas for aggregation
  data = [
      {
          "price": item.price_eur,
          "rating": item.rating,
          "stock": item.stock_count,
          "category": item.category,
          "available": item.is_available,
      }
      for item in items
  ]
  df = pd.DataFrame(data)

  return {
      "total_products": len(df),
      "average_price_eur": round(float(df["price"].mean()), 2),
      "average_rating": round(float(df["rating"].mean()), 2),
      "total_inventory_units": int(df["stock"].sum()),
      "in_stock_rate_pct": round(
          float((df["available"].sum() / len(df)) * 100), 2
      ),
      "top_category_by_volume": df["category"].mode()[0],
  }


@app.get("/analytics/by-category")
def get_category_breakdown(db: Session = Depends(get_db)):
  items = db.query(MarketItem).all()
  if not items:
    return []

  data = [
      {
          "category": item.category,
          "price": item.price_eur,
          "rating": item.rating,
          "stock": item.stock_count,
      }
      for item in items
  ]
  df = pd.DataFrame(data)

  grouped = (
      df.groupby("category")
      .agg(
          product_count=("price", "count"),
          avg_price_eur=("price", "mean"),
          avg_rating=("rating", "mean"),
          total_stock=("stock", "sum"),
      )
      .reset_index()
  )

  grouped["avg_price_eur"] = grouped["avg_price_eur"].round(2)
  grouped["avg_rating"] = grouped["avg_rating"].round(2)

  return grouped.to_dict(orient="records")


@app.post("/pipeline/trigger-sync")
def trigger_pipeline_sync(background_tasks: BackgroundTasks):
  # Runs the ETL worker in the background so API stays fast
  background_tasks.add_task(run_etl_pipeline)
  return {
      "status": "initiated",
      "message": "ETL sync triggered in background.",
  }