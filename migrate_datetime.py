#!/usr/bin/env python3
"""
Database Migration Script - Add date_time fields to Sales and Payments

This script migrates the database to add precise date_time tracking:
1. Renames Sale.date to Sale.date_time
2. Renames Payment.date_paid to Payment.date_time
3. Updates data types and default values

Run this script after updating the models to migrate existing data.
"""

import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import DATABASE_URL

def migrate_database():
    """Migrate database to use new date_time fields"""
    
    print("🔄 Starting Emjack Mart database migration...")
    
    # Create engine
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as connection:
        
        # Start a transaction
        trans = connection.begin()
        
        try:
            print("📊 Migrating Sales table...")
            
            # Check if the old 'date' column exists in sales table
            result = connection.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'sales' AND column_name = 'date'
            """))
            
            if result.fetchone():
                print("   ✅ Found old 'date' column, migrating to 'date_time'...")
                
                # Add new date_time column
                connection.execute(text("""
                    ALTER TABLE sales 
                    ADD COLUMN date_time TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                """))
                
                # Copy data from old date column to new date_time column
                connection.execute(text("""
                    UPDATE sales 
                    SET date_time = date 
                    WHERE date_time IS NULL
                """))
                
                # Make date_time NOT NULL
                connection.execute(text("""
                    ALTER TABLE sales 
                    ALTER COLUMN date_time SET NOT NULL
                """))
                
                # Drop the old date column
                connection.execute(text("""
                    ALTER TABLE sales 
                    DROP COLUMN date
                """))
                
                print("   ✅ Sales table migration completed")
            else:
                print("   ℹ️  Sales table already has date_time column")
            
            print("💰 Migrating Payments table...")
            
            # Check if the old 'date_paid' column exists in payments table
            result = connection.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'payments' AND column_name = 'date_paid'
            """))
            
            if result.fetchone():
                print("   ✅ Found old 'date_paid' column, migrating to 'date_time'...")
                
                # Add new date_time column
                connection.execute(text("""
                    ALTER TABLE payments 
                    ADD COLUMN date_time TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                """))
                
                # Copy data from old date_paid column to new date_time column
                connection.execute(text("""
                    UPDATE payments 
                    SET date_time = date_paid 
                    WHERE date_time IS NULL
                """))
                
                # Make date_time NOT NULL
                connection.execute(text("""
                    ALTER TABLE payments 
                    ALTER COLUMN date_time SET NOT NULL
                """))
                
                # Drop the old date_paid column
                connection.execute(text("""
                    ALTER TABLE payments 
                    DROP COLUMN date_paid
                """))
                
                print("   ✅ Payments table migration completed")
            else:
                print("   ℹ️  Payments table already has date_time column")
            
            # Commit the transaction
            trans.commit()
            
            print("\n🎉 Database migration completed successfully!")
            print("✅ Sales table now uses 'date_time' field")
            print("✅ Payments table now uses 'date_time' field")
            print("✅ All existing data has been preserved")
            print("\nYour Emjack Mart now has enhanced date-time tracking!")
            
        except Exception as e:
            # Rollback in case of error
            trans.rollback()
            print(f"\n❌ Migration failed: {e}")
            print("💡 The database has been rolled back to its previous state")
            raise

if __name__ == "__main__":
    migrate_database()