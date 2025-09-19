#!/usr/bin/env python3
"""
Check Inventory Table Structure
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

def check_inventory_table():
    load_dotenv()
    database_url = os.getenv('DATABASE_URL')
    
    engine = create_engine(database_url)
    
    print("🔍 Checking inventory table structure...")
    
    # Get column names
    result = engine.execute(text("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = 'inventory' 
        ORDER BY ordinal_position
    """))
    
    columns = result.fetchall()
    
    print("📋 Inventory table columns:")
    for col in columns:
        print(f"   - {col[0]} ({col[1]})")
    
    # Show sample data if any
    result = engine.execute(text("SELECT * FROM inventory LIMIT 3"))
    rows = result.fetchall()
    
    if rows:
        print(f"\n📊 Sample data ({len(rows)} rows):")
        for row in rows:
            print(f"   {dict(row)}")
    else:
        print("\n📊 No data in inventory table")

if __name__ == "__main__":
    check_inventory_table()