#!/usr/bin/env python3
"""
Test Supabase connection and troubleshoot network issues
"""

import os
import socket
import psycopg2
from dotenv import load_dotenv

def test_supabase_connection():
    """Test connection to Supabase PostgreSQL"""
    
    print("🔍 Testing Supabase Connection")
    print("=" * 40)
    
    # Load environment variables
    load_dotenv()
    database_url = os.getenv('DATABASE_URL')
    
    if not database_url:
        print("❌ No DATABASE_URL found in .env file")
        return False
    
    # Extract connection details
    if database_url.startswith('postgresql://'):
        # Parse the URL: postgresql://user:password@host:port/database
        url_parts = database_url.replace('postgresql://', '').split('/')
        auth_host = url_parts[0]
        database = url_parts[1] if len(url_parts) > 1 else 'postgres'
        
        if '@' in auth_host:
            auth, host_port = auth_host.split('@')
            if ':' in auth:
                user, password = auth.split(':', 1)
            else:
                user, password = auth, ''
        else:
            print("❌ Invalid database URL format")
            return False
        
        if ':' in host_port:
            host, port = host_port.rsplit(':', 1)
            port = int(port)
        else:
            host, port = host_port, 5432
    
    print(f"📊 Connection Details:")
    print(f"   Host: {host}")
    print(f"   Port: {port}")
    print(f"   Database: {database}")
    print(f"   User: {user}")
    
    # Test DNS resolution
    print(f"\n🌐 Testing DNS resolution for {host}...")
    try:
        ip = socket.gethostbyname(host)
        print(f"✅ DNS resolution successful: {ip}")
    except socket.gaierror as e:
        print(f"❌ DNS resolution failed: {e}")
        print("🔧 Troubleshooting suggestions:")
        print("   1. Check your internet connection")
        print("   2. Try using a different DNS server (8.8.8.8, 1.1.1.1)")
        print("   3. Verify the Supabase hostname is correct")
        print("   4. Check if your firewall is blocking the connection")
        return False
    
    # Test socket connection
    print(f"\n🔌 Testing socket connection to {host}:{port}...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        result = sock.connect_ex((host, port))
        sock.close()
        
        if result == 0:
            print("✅ Socket connection successful")
        else:
            print(f"❌ Socket connection failed with code: {result}")
            return False
    except Exception as e:
        print(f"❌ Socket connection error: {e}")
        return False
    
    # Test PostgreSQL connection
    print(f"\n🐘 Testing PostgreSQL connection...")
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            database=database,
            user=user,
            password=password,
            connect_timeout=10
        )
        print("✅ PostgreSQL connection successful")
        
        # Test a simple query
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print(f"📋 Database version: {version[:50]}...")
        
        cursor.close()
        conn.close()
        
        print("\n🎉 All connection tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ PostgreSQL connection failed: {e}")
        print("\n🔧 Possible solutions:")
        print("   1. Verify your Supabase password is correct")
        print("   2. Check if your IP is allowed in Supabase settings")
        print("   3. Ensure your Supabase project is active")
        return False

if __name__ == "__main__":
    test_supabase_connection()