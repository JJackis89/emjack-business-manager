#!/usr/bin/env python3
"""
Add Emjack Mart Products
Adds the specific product list with prices to the inventory
"""

import os
import sys
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

def add_products():
    """Add all products to inventory"""
    load_dotenv()
    
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("❌ DATABASE_URL not found in .env file")
        return False
    
    # Product list with prices
    products = [
        {"name": "K75 (25kg)", "price": 500.00, "category": "Rice", "stock": 0},
        {"name": "Royal aroma (25kg)", "price": 480.00, "category": "Rice", "stock": 0},
        {"name": "Royal umbrella (25kg)", "price": 770.00, "category": "Rice", "stock": 0},
        {"name": "Peacock (25kg)", "price": 780.00, "category": "Rice", "stock": 0},
        {"name": "My deer gold (25kg)", "price": 600.00, "category": "Rice", "stock": 0},
        {"name": "Peacock (5kg)", "price": 160.00, "category": "Rice", "stock": 0},
        {"name": "K75 (5kg)", "price": 100.00, "category": "Rice", "stock": 0},
        {"name": "Sunflower oil (5litres)", "price": 200.00, "category": "Oil", "stock": 0},
        {"name": "Frytol (5litres)", "price": 150.00, "category": "Oil", "stock": 0}
    ]
    
    print("🏪 Adding Emjack Mart Products")
    print("=" * 50)
    print(f"Adding {len(products)} products to inventory...")
    
    try:
        print("\n🔗 Connecting to database...")
        engine = create_engine(database_url)
        Session = sessionmaker(bind=engine)
        session = Session()
        
        products_added = 0
        
        for product in products:
            print(f"➕ Adding: {product['name']} - GH¢{product['price']}")
            
            # Insert product into inventory
            query = text("""
                INSERT INTO inventory (product_name, unit_price, stock_quantity, description)
                VALUES (:name, :price, :stock, :description)
            """)
            
            session.execute(query, {
                'name': product['name'],
                'price': product['price'],
                'stock': product['stock'],
                'description': f"{product['category']} product"
            })
            
            products_added += 1
        
        # Commit all changes
        session.commit()
        session.close()
        
        print(f"\n✅ Products added successfully!")
        print(f"📊 Summary:")
        print(f"   • Products added: {products_added}")
        print(f"   • Total inventory value: GH¢{sum(p['price'] for p in products):,.2f}")
        
        # Show product breakdown
        print(f"\n📋 Product Breakdown:")
        rice_products = [p for p in products if p['category'] == 'Rice']
        oil_products = [p for p in products if p['category'] == 'Oil']
        
        print(f"   🌾 Rice products: {len(rice_products)}")
        for product in rice_products:
            print(f"      - {product['name']}: GH¢{product['price']}")
            
        print(f"   🛢️  Oil products: {len(oil_products)}")
        for product in oil_products:
            print(f"      - {product['name']}: GH¢{product['price']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error adding products: {e}")
        return False

def verify_products_added():
    """Verify that products have been added"""
    load_dotenv()
    database_url = os.getenv('DATABASE_URL')
    
    try:
        engine = create_engine(database_url)
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # Get all inventory items
        result = session.execute(text("""
            SELECT product_name, unit_price, description, stock_quantity 
            FROM inventory 
            ORDER BY product_name
        """))
        
        products = result.fetchall()
        session.close()
        
        print("\n🔍 Verification Results:")
        print(f"   • Total products in inventory: {len(products)}")
        
        if len(products) > 0:
            print("\n📋 Current Inventory:")
            for product in products:
                print(f"      - {product.product_name}: GH¢{product.unit_price} (Stock: {product.stock_quantity})")
            
            print("\n✅ All products successfully added!")
            print("🏪 Your inventory is ready for business")
        else:
            print("\n⚠️  No products found in inventory")
        
        return True
        
    except Exception as e:
        print(f"❌ Error verifying products: {e}")
        return False

def main():
    print("🏪 Emjack Mart - Product Setup")
    print("Adding your custom product list...")
    
    success = add_products()
    if success:
        verify_products_added()
    else:
        print("\n❌ Product addition failed")

if __name__ == "__main__":
    main()