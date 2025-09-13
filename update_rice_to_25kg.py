#!/usr/bin/env python3
"""
Update Rice products from 50kg to 25kg
"""

from database import get_db
from models import Inventory

def update_rice_products():
    """Update all Rice products from 50kg to 25kg"""
    db = next(get_db())
    
    try:
        # Find all Rice products with 50kg in the name
        rice_products = db.query(Inventory).filter(
            Inventory.product_name.like('%Rice%'),
            Inventory.product_name.like('%50kg%')
        ).all()
        
        print("Found Rice products to update:")
        for product in rice_products:
            print(f"- {product.product_name}")
        
        # Update each Rice product from 50kg to 25kg
        updated_count = 0
        for product in rice_products:
            old_name = product.product_name
            new_name = old_name.replace("(50kg)", "(25kg)")
            product.product_name = new_name
            print(f"Updated: {old_name} → {new_name}")
            updated_count += 1
        
        # Commit changes
        db.commit()
        print(f"\n✅ Successfully updated {updated_count} Rice products from 50kg to 25kg")
        
        # Show updated products
        print("\nUpdated Rice products:")
        rice_products_updated = db.query(Inventory).filter(
            Inventory.product_name.like('%Rice%')
        ).all()
        
        for product in rice_products_updated:
            print(f"- {product.product_name}")
            
    except Exception as e:
        db.rollback()
        print(f"❌ Error updating products: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("🍚 Updating Rice products from 50kg to 25kg...")
    update_rice_products()
    print("✨ Update complete!")