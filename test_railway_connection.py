#!/usr/bin/env python3
"""
Test Railway PostgreSQL Database Connection
"""
import os
import sys
import psycopg2
from dotenv import load_dotenv

def test_railway_connection():
    """Test connection to Railway PostgreSQL database"""
    load_dotenv()
    
    database_url = os.getenv('DATABASE_URL')
    print("🚂 Testing Railway PostgreSQL Connection")
    print("=" * 50)
    
    if not database_url:
        print("❌ DATABASE_URL not found in .env file")
        return False
    
    if 'railway' not in database_url:
        print("⚠️  DATABASE_URL doesn't appear to be Railway")
        print(f"Current URL: {database_url}")
    
    try:
        print("🔗 Connecting to Railway database...")
        
        # Test the connection
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor()
        
        # Test basic query
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        
        # Test our tables exist
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_type = 'BASE TABLE'
            ORDER BY table_name;
        """)
        tables = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        print("✅ Railway connection successful!")
        print(f"🗄️  PostgreSQL Version: {version[0]}")
        print(f"📋 Found {len(tables)} tables:")
        for table in tables:
            print(f"   - {table[0]}")
        
        return True
        
    except Exception as e:
        print(f"❌ Railway connection failed: {e}")
        return False

def main():
    success = test_railway_connection()
    if success:
        print("\n🎉 Railway database is ready!")
        print("✅ You can now start the business manager")
    else:
        print("\n❌ Railway connection failed")
        print("Please check your DATABASE_URL in .env file")

if __name__ == "__main__":
    main()