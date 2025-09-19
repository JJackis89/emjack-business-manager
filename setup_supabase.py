#!/usr/bin/env python3
"""
Supabase PostgreSQL Setup Script for Emjack Business Manager
This script configures the application to use Supabase PostgreSQL database
"""

import os
from dotenv import load_dotenv, set_key

def setup_supabase():
    """Setup Supabase PostgreSQL configuration"""
    
    print("🚀 Setting up Supabase PostgreSQL for Emjack Business Manager")
    print("=" * 60)
    
    # Load existing .env file if it exists
    env_file = ".env"
    load_dotenv(env_file)
    
    # Your Supabase connection details
    supabase_url = "postgresql://postgres:[YOUR-PASSWORD]@db.jklklqzhnlkpqlydpqro.supabase.co:5432/postgres"
    
    print("Please provide your Supabase database password:")
    print("(This is the password you set when creating your Supabase project)")
    password = input("Enter your Supabase database password: ").strip()
    
    if not password:
        print("❌ Password cannot be empty. Please run the script again.")
        return False
    
    # Replace the placeholder with actual password
    database_url = supabase_url.replace("[YOUR-PASSWORD]", password)
    
    # Update .env file with Supabase configuration
    try:
        # Set the new database URL
        set_key(env_file, "DATABASE_URL", database_url)
        
        # Set database type
        set_key(env_file, "DB_TYPE", "postgresql")
        
        # Set Supabase specific settings
        set_key(env_file, "DB_PROVIDER", "supabase")
        
        print("\n✅ Supabase configuration saved to .env file")
        print(f"🔗 Database URL: {database_url[:50]}...")
        
        print("\n📋 Configuration Summary:")
        print(f"   Provider: Supabase PostgreSQL")
        print(f"   Host: db.jklklqzhnlkpqlydpqro.supabase.co")
        print(f"   Port: 5432")
        print(f"   Database: postgres")
        print(f"   User: postgres")
        
        print("\n🔄 Next Steps:")
        print("1. Run 'python init_db.py' to create the database tables")
        print("2. Start the application with 'python main.py'")
        
        return True
        
    except Exception as e:
        print(f"❌ Error updating .env file: {e}")
        return False

if __name__ == "__main__":
    try:
        success = setup_supabase()
        if success:
            print("\n🎉 Supabase setup completed successfully!")
        else:
            print("\n❌ Setup failed. Please check the errors above.")
    except KeyboardInterrupt:
        print("\n\n⚠️ Setup cancelled by user.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")