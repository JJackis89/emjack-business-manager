#!/usr/bin/env python3
"""
Railway Database Setup Script
Automatically creates all tables in your Railway PostgreSQL database
"""

import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from models import Base
from config import DATABASE_URL

def setup_railway_database():
    """Setup tables in Railway PostgreSQL database"""
    
    print("🚂 Railway Database Setup")
    print("=" * 50)
    
    # Check if we have a database URL
    if not DATABASE_URL:
        print("❌ No DATABASE_URL found!")
        print("Please update your .env file with Railway connection string")
        return False
    
    # Check if it's a cloud database
    if "localhost" in DATABASE_URL:
        print("⚠️  Still using local database!")
        print("Please update .env with your Railway PostgreSQL URL")
        print("\nExample:")
        print("DATABASE_URL=postgresql://postgres:password@roundhouse.proxy.rlwy.net:12345/railway")
        return False
    
    try:
        print(f"🔗 Connecting to Railway database...")
        
        # Create engine
        engine = create_engine(DATABASE_URL)
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            print(f"✅ Connected to PostgreSQL: {version[:50]}...")
        
        # Create all tables
        print("📋 Creating database tables...")
        Base.metadata.create_all(bind=engine)
        
        # Verify tables were created
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
                ORDER BY table_name;
            """))
            tables = [row[0] for row in result.fetchall()]
        
        print("✅ Tables created successfully:")
        for table in tables:
            print(f"   📋 {table}")
        
        print("\n🎉 Railway database setup complete!")
        print("✅ Your app is now connected to Railway PostgreSQL")
        print("🛡️  Data loss protection: Railway handles backups automatically")
        print("🌐 Access from anywhere: Cloud-based database")
        
        return True
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        print("\nTroubleshooting:")
        print("1. Check your Railway DATABASE_URL is correct")
        print("2. Ensure Railway database is running")
        print("3. Verify network connection")
        return False

def test_database_operations():
    """Test basic database operations"""
    try:
        from database import SessionLocal
        from models import Client, Inventory
        
        print("\n🧪 Testing database operations...")
        
        db = SessionLocal()
        
        # Test client creation
        test_client = Client(
            name="Test Client",
            phone="0000000000", 
            address="Test Address"
        )
        db.add(test_client)
        db.commit()
        
        # Test client retrieval
        clients = db.query(Client).all()
        print(f"✅ Client operations: {len(clients)} clients")
        
        # Clean up test data
        db.query(Client).filter(Client.name == "Test Client").delete()
        db.commit()
        db.close()
        
        print("✅ Database operations working perfectly!")
        
    except Exception as e:
        print(f"⚠️  Database test failed: {e}")

if __name__ == "__main__":
    success = setup_railway_database()
    
    if success:
        test_database_operations()
        print("\n🚀 Ready to start your business app!")
        print("Run: python -m uvicorn main:app --port 8002")
    else:
        print("\n📝 Next steps:")
        print("1. Get Railway PostgreSQL URL from https://railway.app")
        print("2. Update .env file with the URL")
        print("3. Run this script again: python setup_railway.py")