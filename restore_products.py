#!/usr/bin/env python3
"""
Script to restore the original product inventory
"""

from database import SessionLocal
from models import Inventory

def restore_products():
    db = SessionLocal()
    
    try:
        print("🔄 Restoring your original products...")
        
        # Your original products
        products = [
            # Peacock Rice
            {"product_name": "Peacock Rice", "stock_quantity": 50, "unit_price": 780.00, "unit": "25kg"},
            
            # K75 Rice (two sizes)
            {"product_name": "K75 Rice", "stock_quantity": 50, "unit_price": 500.00, "unit": "25kg"},
            {"product_name": "K75 Rice", "stock_quantity": 50, "unit_price": 100.00, "unit": "5kg"},
            
            # My Dear Gold Rice
            {"product_name": "My Dear Gold Rice", "stock_quantity": 50, "unit_price": 600.00, "unit": "25kg"},
            
            # Royal Aroma Rice
            {"product_name": "Royal Aroma Rice", "stock_quantity": 50, "unit_price": 480.00, "unit": "25kg"},
            
            # Umbrella Rice (two sizes)
            {"product_name": "Umbrella Rice", "stock_quantity": 50, "unit_price": 770.00, "unit": "25kg"},
            {"product_name": "Umbrella Rice", "stock_quantity": 50, "unit_price": 160.00, "unit": "5kg"},
            
            # Oils
            {"product_name": "Frytol Oil", "stock_quantity": 30, "unit_price": 150.00, "unit": "5L"},
            {"product_name": "Sunflower Oil", "stock_quantity": 30, "unit_price": 200.00, "unit": "5L"},
        ]
        
        added_count = 0
        for product_data in products:
            # Create inventory item
            inventory_item = Inventory(
                product_name=product_data["product_name"],
                stock_quantity=product_data["stock_quantity"],
                unit_price=product_data["unit_price"],
                unit=product_data.get("unit", "piece")
            )
            
            db.add(inventory_item)
            added_count += 1
            print(f"✅ Added: {product_data['product_name']} ({product_data['unit']}) - GH₵{product_data['unit_price']}")
        
        db.commit()
        
        print(f"\n🎉 Successfully restored {added_count} products to your inventory!")
        print("\nYour products are now available in the system:")
        print("- Peacock Rice (25kg)")
        print("- K75 Rice (25kg & 5kg)")
        print("- My Dear Gold Rice (25kg)")
        print("- Royal Aroma Rice (25kg)")
        print("- Umbrella Rice (25kg & 5kg)")
        print("- Frytol Oil (5L)")
        print("- Sunflower Oil (5L)")
        
    except Exception as e:
        print(f"❌ Error restoring products: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    restore_products()