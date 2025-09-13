#!/usr/bin/env python3
"""
Add Emjack Mart Product Inventory
Adds Rice brands and Oil products to the inventory
"""

import os
import sys
from decimal import Decimal

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal
from models import Inventory

def add_emjack_mart_products():
    """Add main products for Emjack Mart"""
    
    print("🛍️  Adding Emjack Mart Product Inventory...")
    
    db = SessionLocal()
    
    try:
        # Rice products with different brands
        rice_products = [
            {
                "product_name": "Rice - Peacock (50kg)",
                "stock_quantity": 20,
                "unit_price": Decimal("450.00"),
                "description": "Premium Peacock brand rice, 50kg bag"
            },
            {
                "product_name": "Rice - K75 (50kg)",
                "stock_quantity": 15,
                "unit_price": Decimal("420.00"),
                "description": "K75 brand rice, 50kg bag"
            },
            {
                "product_name": "Rice - Royal Aroma (50kg)",
                "stock_quantity": 25,
                "unit_price": Decimal("480.00"),
                "description": "Royal Aroma premium rice, 50kg bag"
            },
            {
                "product_name": "Rice - My Dear Gold (50kg)",
                "stock_quantity": 18,
                "unit_price": Decimal("435.00"),
                "description": "My Dear Gold brand rice, 50kg bag"
            },
            {
                "product_name": "Rice - Umbrella (50kg)",
                "stock_quantity": 22,
                "unit_price": Decimal("410.00"),
                "description": "Umbrella brand rice, 50kg bag"
            }
        ]
        
        # Oil products
        oil_products = [
            {
                "product_name": "Cooking Oil - 1 Liter",
                "stock_quantity": 50,
                "unit_price": Decimal("35.00"),
                "description": "Premium cooking oil, 1 liter bottle"
            },
            {
                "product_name": "Cooking Oil - 2 Liter",
                "stock_quantity": 30,
                "unit_price": Decimal("68.00"),
                "description": "Premium cooking oil, 2 liter bottle"
            },
            {
                "product_name": "Cooking Oil - 5 Liter",
                "stock_quantity": 15,
                "unit_price": Decimal("165.00"),
                "description": "Premium cooking oil, 5 liter gallon"
            },
            {
                "product_name": "Palm Oil - 1 Liter",
                "stock_quantity": 25,
                "unit_price": Decimal("28.00"),
                "description": "Pure palm oil, 1 liter bottle"
            }
        ]
        
        # Combine all products
        all_products = rice_products + oil_products
        
        # Check for existing products and add new ones
        for product_data in all_products:
            existing = db.query(Inventory).filter(
                Inventory.product_name == product_data["product_name"]
            ).first()
            
            if existing:
                print(f"   ⚠️  Product '{product_data['product_name']}' already exists, skipping...")
            else:
                new_product = Inventory(**product_data)
                db.add(new_product)
                print(f"   ✅ Added: {product_data['product_name']} - Stock: {product_data['stock_quantity']}, Price: ₵{product_data['unit_price']}")
        
        # Commit all changes
        db.commit()
        
        print("\n🎉 Emjack Mart inventory successfully updated!")
        print("\n📦 Your product lineup:")
        print("🌾 RICE BRANDS:")
        for product in rice_products:
            print(f"   • {product['product_name']} - ₵{product['unit_price']}")
        
        print("\n🛢️  OIL PRODUCTS:")
        for product in oil_products:
            print(f"   • {product['product_name']} - ₵{product['unit_price']}")
        
        print(f"\n📊 Total products: {len(all_products)}")
        print("💰 Ready for sales transactions!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error adding products: {e}")
        raise
    
    finally:
        db.close()

if __name__ == "__main__":
    add_emjack_mart_products()