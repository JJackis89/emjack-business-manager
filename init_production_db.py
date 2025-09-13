"""
Production Database Initialization Script
Run this after Vercel deployment to set up your database
"""
import os
import requests
from sqlalchemy import create_engine, text

def initialize_production_db():
    # This will use your production DATABASE_URL
    database_url = os.getenv("DATABASE_URL")
    
    if not database_url:
        print("❌ DATABASE_URL not found!")
        return
    
    print("🔄 Connecting to production database...")
    engine = create_engine(database_url)
    
    # Create tables
    print("🔄 Creating database tables...")
    from models import Base
    Base.metadata.create_all(bind=engine)
    
    # Add sample products
    print("🔄 Adding initial products...")
    from database import SessionLocal
    from models import Inventory
    from decimal import Decimal
    
    db = SessionLocal()
    
    products = [
        {"product_name": "Rice - Peacock (25kg)", "unit_price": Decimal("780.00"), "stock_quantity": 50},
        {"product_name": "Rice - Peacock (5kg)", "unit_price": Decimal("160.00"), "stock_quantity": 100},
        {"product_name": "Cooking Oil - Frytol (1L)", "unit_price": Decimal("28.00"), "stock_quantity": 200},
        {"product_name": "Cooking Oil - Frytol (2L)", "unit_price": Decimal("55.00"), "stock_quantity": 150},
        {"product_name": "Sugar (1kg)", "unit_price": Decimal("12.00"), "stock_quantity": 300},
    ]
    
    for product_data in products:
        existing = db.query(Inventory).filter(Inventory.product_name == product_data["product_name"]).first()
        if not existing:
            product = Inventory(**product_data)
            db.add(product)
    
    db.commit()
    db.close()
    
    print("✅ Production database initialized successfully!")

if __name__ == "__main__":
    initialize_production_db()