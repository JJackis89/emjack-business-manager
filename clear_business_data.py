#!/usr/bin/env python3
"""
Clear All Business Data
Safely deletes all sales, clients, and payments data from the database
Keeps inventory data intact
"""

import os
import sys
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

def clear_business_data():
    """Clear all sales, clients, and payments data"""
    load_dotenv()
    
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("❌ DATABASE_URL not found in .env file")
        return False
    
    print("🗑️  Database Data Clearing Tool")
    print("=" * 50)
    print("This will DELETE ALL of the following data:")
    print("• All Sales records")
    print("• All Client records") 
    print("• All Payment records")
    print("• Inventory will be KEPT")
    print("=" * 50)
    
    # Confirm deletion
    confirm = input("Are you sure you want to delete all data? Type 'DELETE' to confirm: ")
    if confirm != 'DELETE':
        print("❌ Operation cancelled")
        return False
    
    try:
        print("\n🔗 Connecting to database...")
        engine = create_engine(database_url)
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # Delete in the correct order to respect foreign key constraints
        print("🗑️  Deleting payments...")
        payments_deleted = session.execute(text("DELETE FROM payments")).rowcount
        
        print("🗑️  Deleting sales...")
        sales_deleted = session.execute(text("DELETE FROM sales")).rowcount
        
        print("🗑️  Deleting clients...")
        clients_deleted = session.execute(text("DELETE FROM clients")).rowcount
        
        # Commit the changes
        session.commit()
        session.close()
        
        print("\n✅ Data cleared successfully!")
        print(f"📊 Summary:")
        print(f"   • Payments deleted: {payments_deleted}")
        print(f"   • Sales deleted: {sales_deleted}")
        print(f"   • Clients deleted: {clients_deleted}")
        print("\n🎯 Your inventory data has been preserved")
        print("📝 You can now enter your data manually")
        
        return True
        
    except Exception as e:
        print(f"❌ Error clearing data: {e}")
        return False

def verify_data_cleared():
    """Verify that data has been cleared"""
    load_dotenv()
    database_url = os.getenv('DATABASE_URL')
    
    try:
        engine = create_engine(database_url)
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # Count remaining records
        sales_count = session.execute(text("SELECT COUNT(*) FROM sales")).scalar()
        clients_count = session.execute(text("SELECT COUNT(*) FROM clients")).scalar()
        payments_count = session.execute(text("SELECT COUNT(*) FROM payments")).scalar()
        inventory_count = session.execute(text("SELECT COUNT(*) FROM inventory")).scalar()
        
        session.close()
        
        print("\n🔍 Verification Results:")
        print(f"   • Sales: {sales_count} records")
        print(f"   • Clients: {clients_count} records")
        print(f"   • Payments: {payments_count} records")
        print(f"   • Inventory: {inventory_count} records (preserved)")
        
        if sales_count == 0 and clients_count == 0 and payments_count == 0:
            print("\n✅ All business data successfully cleared!")
            print("🏪 Your business is ready for fresh data entry")
        else:
            print("\n⚠️  Some data may still remain")
        
        return True
        
    except Exception as e:
        print(f"❌ Error verifying data: {e}")
        return False

def main():
    print("🏪 Emjack Business Manager - Data Clearing Tool")
    print("🚨 WARNING: This will permanently delete business data!")
    
    success = clear_business_data()
    if success:
        verify_data_cleared()
    else:
        print("\n❌ Data clearing failed")

if __name__ == "__main__":
    main()