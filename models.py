import datetime
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    Integer,
    String,
    create_engine,
)
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./market_data.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class MarketItem(Base):
  __tablename__ = "market_items"

  id = Column(Integer, primary_key=True, index=True)
  external_id = Column(String, unique=True, index=True)
  title = Column(String)
  category = Column(String, index=True)
  price_eur = Column(Float)
  rating = Column(Float)
  stock_count = Column(Integer)
  is_available = Column(Boolean, default=True)
  last_updated = Column(DateTime, default=datetime.datetime.utcnow)


# Automatically initialize the database table
Base.metadata.create_all(bind=engine)