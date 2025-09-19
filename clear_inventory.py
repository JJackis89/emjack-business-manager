#!/usr/bin/env python3
"""
Clear All Inventory Data
Safely deletes all products and price list from the database
"""

import os
import sys
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

def clear_inventory_data():
    """Clear all inventory/product data"""
    load_dotenv()
    
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("❌ DATABASE_URL not found in .env file")
        return False
    
    print("🗑️  Inventory Data Clearing Tool")
    print("=" * 50)
    print("This will DELETE ALL inventory/product data:")
    print("• All Products")
    print("• All Price information")
    print("• All Stock quantities")
    print("=" * 50)
    
    # Confirm deletion
    confirm = input("Are you sure you want to delete all inventory? Type 'DELETE' to confirm: ")
    if confirm != 'DELETE':
        print("❌ Operation cancelled")
        return False
    
    try:
        print("\n🔗 Connecting to database...")
        engine = create_engine(database_url)
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # Delete all inventory items
        print("🗑️  Deleting all inventory items...")
        inventory_deleted = session.execute(text("DELETE FROM inventory")).rowcount
        
        # Commit the changes
        session.commit()
        session.close()
        
        print("\n✅ Inventory cleared successfully!")
        print(f"📊 Summary:")
        print(f"   • Inventory items deleted: {inventory_deleted}")
        print("\n📝 You can now add your specific products and prices")
        
        return True
        
    except Exception as e:
        print(f"❌ Error clearing inventory: {e}")
        return False

def verify_inventory_cleared():
    """Verify that inventory has been cleared"""
    load_dotenv()
    database_url = os.getenv('DATABASE_URL')
    
    try:
        engine = create_engine(database_url)
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # Count remaining inventory records
        inventory_count = session.execute(text("SELECT COUNT(*) FROM inventory")).scalar()
        
        session.close()
        
        print("\n🔍 Verification Results:")
        print(f"   • Inventory items: {inventory_count} records")
        
        if inventory_count == 0:
            print("\n✅ All inventory data successfully cleared!")
            print("🏪 Ready for your custom product list")
        else:
            print("\n⚠️  Some inventory data may still remain")
        
        return True
        
    except Exception as e:
        print(f"❌ Error verifying inventory: {e}")
        return False

def main():
    print("🏪 Emjack Business Manager - Inventory Clearing Tool")
    print("🚨 WARNING: This will permanently delete all products!")
    
    success = clear_inventory_data()
    if success:
        verify_inventory_cleared()
    else:
        print("\n❌ Inventory clearing failed")

if __name__ == "__main__":
    main()