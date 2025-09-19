#!/usr/bin/env python3
"""
Clear all data from the Business Manager database
This script will remove all data with backup protection
"""

from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Client, Sale, Payment, Inventory

def clear_all_data():
    """Clear all data from all tables with backup protection"""
    print("🔗 Connecting to database: postgresql://postgres:Peekay1104@localhost:5432/bu...")
    print("✅ Database connection configured successfully")
    
    # Create backup before clearing
    print("🛡️  Creating backup before clearing data...")
    import backup
    backup_file = backup.create_backup()
    if backup_file:
        print(f"✅ Backup created: {backup_file}")
    else:
        print("❌ Backup failed! Aborting clear operation for safety.")
        return
    
    # Add confirmation
    print("\n⚠️  WARNING: This will delete ALL data from the database!")
    print("📁 A backup has been created, but please confirm:")
    response = input("Type 'YES DELETE ALL' to confirm: ")
    
    if response != "YES DELETE ALL":
        print("🚫 Operation cancelled for safety.")
        return
    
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
        print(f"🛡️  Your data is safely backed up in: {backup_file}")
        print(f"🔄 To restore from backup: python backup.py restore {backup_file}")
        
        print("\nYou can now:")
        print("  1. Visit http://localhost:8002/clients to add your clients")
        print("  2. Visit http://localhost:8002/inventory to add your products")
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
    print("🔗 Connecting to database: postgresql://postgres:Peekay1104@localhost:5432/bu...")
    print("✅ Database connection configured successfully")
    
    # Clear all data with protection
    clear_all_data()
    
    # Verify the database is empty
    verify_empty_database()
    
    print("\n🚀 Ready to start with your business data!")