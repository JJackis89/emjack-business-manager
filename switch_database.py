#!/usr/bin/env python3
"""
Database Provider Switcher for Emjack Business Manager
Allows switching between Railway and Supabase PostgreSQL
"""

import os
from dotenv import load_dotenv, set_key

def switch_to_railway():
    """Switch back to Railway PostgreSQL"""
    env_file = ".env"
    
    # Railway connection string
    railway_url = "postgresql://postgres:QWfdpLdnQyWhEMDfEEOPfNZsGLjDlEWr@gondola.proxy.rlwy.net:38593/railway"
    
    set_key(env_file, "DATABASE_URL", railway_url)
    set_key(env_file, "DB_PROVIDER", "railway")
    
    print("✅ Switched to Railway PostgreSQL")
    print("🔗 Railway connection configured")

def switch_to_supabase():
    """Switch to Supabase PostgreSQL"""
    env_file = ".env"
    
    print("Enter your Supabase database password:")
    password = input("Password: ").strip()
    
    if not password:
        print("❌ Password required")
        return False
    
    # Supabase connection string
    supabase_url = f"postgresql://postgres:{password}@db.jklklqzhnlkpqlydpqro.supabase.co:5432/postgres"
    
    set_key(env_file, "DATABASE_URL", supabase_url)
    set_key(env_file, "DB_PROVIDER", "supabase")
    
    print("✅ Switched to Supabase PostgreSQL")
    print("🔗 Supabase connection configured")
    return True

def show_current_provider():
    """Show current database provider"""
    load_dotenv()
    db_provider = os.getenv('DB_PROVIDER', 'unknown')
    database_url = os.getenv('DATABASE_URL', '')
    
    print(f"📊 Current Database Provider: {db_provider}")
    if 'railway' in database_url:
        print("🚂 Using Railway PostgreSQL")
    elif 'supabase' in database_url:
        print("🚀 Using Supabase PostgreSQL")
    else:
        print("❓ Unknown provider")

def main():
    print("🔀 Database Provider Switcher")
    print("=" * 35)
    
    show_current_provider()
    
    print("\nOptions:")
    print("1. Switch to Railway PostgreSQL")
    print("2. Switch to Supabase PostgreSQL") 
    print("3. Show current provider")
    print("4. Exit")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        switch_to_railway()
    elif choice == "2":
        switch_to_supabase()
    elif choice == "3":
        show_current_provider()
    elif choice == "4":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()