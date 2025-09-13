#!/usr/bin/env python3
"""
Update product prices and add new products for Emjack Mart
"""

from database import get_db
from models import Inventory
from decimal import Decimal

def update_products():
    """Update existing prices and add new products"""
    db = next(get_db())
    
    try:
        print("🔄 Updating product prices and inventory...")
        
        # Price updates for existing Rice products (25kg)
        rice_updates = {
            "Rice - Peacock (25kg)": Decimal("780.00"),
            "Rice - K75 (25kg)": Decimal("500.00"), 
            "Rice - My Dear Gold (25kg)": Decimal("600.00"),
            "Rice - Umbrella (25kg)": Decimal("770.00")
        }
        
        # Update existing Rice prices
        updated_count = 0
        for product_name, new_price in rice_updates.items():
            product = db.query(Inventory).filter(Inventory.product_name == product_name).first()
            if product:
                old_price = product.unit_price
                product.unit_price = new_price
                print(f"✏️  {product_name}: ₵{old_price} → ₵{new_price}")
                updated_count += 1
            else:
                print(f"⚠️  Product not found: {product_name}")
        
        # New Rice products (5kg)
        new_rice_products = [
            {
                "product_name": "Rice - Peacock (5kg)",
                "unit_price": Decimal("450.00"),
                "stock_quantity": 30,
                "description": "Premium Peacock Rice - 5kg bag"
            },
            {
                "product_name": "Rice - K75 (5kg)", 
                "unit_price": Decimal("100.00"),
                "stock_quantity": 25,
                "description": "K75 Rice - 5kg bag"
            }
        ]
        
        # New Cooking Oil products
        new_oil_products = [
            {
                "product_name": "Sunflower Oil - 5 Liter",
                "unit_price": Decimal("200.00"),
                "stock_quantity": 20,
                "description": "Premium Sunflower Cooking Oil - 5L"
            },
            {
                "product_name": "Frytol Oil - 5 Liter",
                "unit_price": Decimal("150.00"),
                "stock_quantity": 15,
                "description": "Frytol Cooking Oil - 5L"
            }
        ]
        
        # Add new Rice products
        print("\n🍚 Adding new Rice products (5kg):")
        for product_data in new_rice_products:
            # Check if product already exists
            existing = db.query(Inventory).filter(Inventory.product_name == product_data["product_name"]).first()
            if existing:
                print(f"⚠️  {product_data['product_name']} already exists, skipping...")
            else:
                new_product = Inventory(**product_data)
                db.add(new_product)
                print(f"➕ {product_data['product_name']} - ₵{product_data['unit_price']} (Stock: {product_data['stock_quantity']})")
        
        # Add new Oil products
        print("\n🛢️  Adding new Cooking Oil products:")
        for product_data in new_oil_products:
            # Check if product already exists
            existing = db.query(Inventory).filter(Inventory.product_name == product_data["product_name"]).first()
            if existing:
                print(f"⚠️  {product_data['product_name']} already exists, skipping...")
            else:
                new_product = Inventory(**product_data)
                db.add(new_product)
                print(f"➕ {product_data['product_name']} - ₵{product_data['unit_price']} (Stock: {product_data['stock_quantity']})")
        
        # Commit all changes
        db.commit()
        print(f"\n✅ Successfully updated {updated_count} existing products and added new products!")
        
        # Show all current products
        print("\n📋 Current Emjack Mart Inventory:")
        products = db.query(Inventory).order_by(Inventory.product_name).all()
        
        rice_products = [p for p in products if "Rice" in p.product_name]
        oil_products = [p for p in products if "Oil" in p.product_name]
        
        print("\n🌾 RICE PRODUCTS:")
        for product in rice_products:
            print(f"   • {product.product_name} - ₵{product.unit_price} (Stock: {product.stock_quantity})")
            
        print("\n🛢️  OIL PRODUCTS:")
        for product in oil_products:
            print(f"   • {product.product_name} - ₵{product.unit_price} (Stock: {product.stock_quantity})")
            
    except Exception as e:
        db.rollback()
        print(f"❌ Error updating products: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("🏪 Updating Emjack Mart product prices and inventory...")
    update_products()
    print("✨ Update complete!")