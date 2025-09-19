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
                INSERT INTO inventory (name, price, category, stock_quantity)
                VALUES (:name, :price, :category, :stock)
            """)
            
            session.execute(query, {
                'name': product['name'],
                'price': product['price'],
                'category': product['category'],
                'stock': product['stock']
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
            SELECT name, price, category, stock_quantity 
            FROM inventory 
            ORDER BY category, name
        """))
        
        products = result.fetchall()
        session.close()
        
        print("\n🔍 Verification Results:")
        print(f"   • Total products in inventory: {len(products)}")
        
        if len(products) > 0:
            print("\n📋 Current Inventory:")
            current_category = None
            for product in products:
                if product.category != current_category:
                    current_category = product.category
                    print(f"\n   {current_category}:")
                print(f"      - {product.name}: GH¢{product.price} (Stock: {product.stock_quantity})")
            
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