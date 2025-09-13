#!/usr/bin/env python3
"""
Clear all data from the Business Manager database
This script will remove all sample data so you can start fresh
"""

from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Client, Sale, Payment, Inventory

def clear_all_data():
    """Clear all data from all tables"""
    db = SessionLocal()
    
    try:
        print("🗑️  Clearing all data from Business Manager database...")
        
        # Delete all records from each table (order matters due to foreign keys)
        print("  - Clearing payments...")
        payments_deleted = db.query(Payment).delete()
        print(f"    ✅ Deleted {payments_deleted} payments")
        
        print("  - Clearing sales...")
        sales_deleted = db.query(Sale).delete()
        print(f"    ✅ Deleted {sales_deleted} sales")
        
        print("  - Clearing clients...")
        clients_deleted = db.query(Client).delete()
        print(f"    ✅ Deleted {clients_deleted} clients")
        
        print("  - Clearing inventory...")
        inventory_deleted = db.query(Inventory).delete()
        print(f"    ✅ Deleted {inventory_deleted} inventory items")
        
        # Commit the changes
        db.commit()
        
        print("\n🎉 All data cleared successfully!")
        print("📊 Database is now empty and ready for your business data")
        print("\nYou can now:")
        print("  1. Visit http://localhost:8001/clients to add your clients")
        print("  2. Visit http://localhost:8001/inventory to add your products")
        print("  3. Start recording sales and payments")
        
    except Exception as e:
        print(f"❌ Error clearing data: {e}")
        db.rollback()
        raise
    finally:
        db.close()

def verify_empty_database():
    """Verify that all tables are empty"""
    db = SessionLocal()
    
    try:
        client_count = db.query(Client).count()
        sale_count = db.query(Sale).count()
        payment_count = db.query(Payment).count()
        inventory_count = db.query(Inventory).count()
        
        print(f"\n📈 Database Status:")
        print(f"  - Clients: {client_count}")
        print(f"  - Sales: {sale_count}")
        print(f"  - Payments: {payment_count}")
        print(f"  - Inventory: {inventory_count}")
        
        if client_count == 0 and sale_count == 0 and payment_count == 0 and inventory_count == 0:
            print("✅ Database is completely empty")
        else:
            print("⚠️  Database still contains some data")
            
    finally:
        db.close()

if __name__ == "__main__":
    # Clear all data
    clear_all_data()
    
    # Verify the database is empty
    verify_empty_database()
    
    print("\n🚀 Ready to start with your business data!")