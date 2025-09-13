from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import DATABASE_URL
import os

# Validate that we have a DATABASE_URL
if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured. Check your environment variables.")

print(f"🔗 Connecting to database: {DATABASE_URL[:50]}...")

try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    print("✅ Database connection configured successfully")
except Exception as e:
    print(f"❌ Database connection error: {e}")
    raise

Base = declarative_base()

def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()