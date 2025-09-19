#!/usr/bin/env python3
"""
Test Supabase connection with different methods
"""

import socket
import psycopg2
from urllib.parse import urlparse

def test_connection_methods():
    """Test different ways to connect to Supabase"""
    
    # Your database URL
    database_url = "postgresql://postgres:Peekay1104@db.jklklqzhnlkpqlydpqro.supabase.co:5432/postgres"
    
    print("🔍 Testing Supabase connection methods...")
    print("=" * 50)
    
    # Parse the URL
    parsed = urlparse(database_url)
    host = parsed.hostname
    port = parsed.port or 5432
    
    print(f"Host: {host}")
    print(f"Port: {port}")
    
    # Test 1: Try to resolve hostname
    print("\n1. Testing hostname resolution...")
    try:
        ip_addresses = socket.getaddrinfo(host, port, socket.AF_UNSPEC, socket.SOCK_STREAM)
        print(f"✅ Resolved {host} to:")
        for addr in ip_addresses:
            print(f"   - {addr[4][0]} (IPv{6 if ':' in addr[4][0] else 4})")
    except Exception as e:
        print(f"❌ Hostname resolution failed: {e}")
        return False
    
    # Test 2: Try direct connection
    print("\n2. Testing direct socket connection...")
    try:
        for addr_info in ip_addresses:
            ip = addr_info[4][0]
            print(f"Trying {ip}...")
            
            sock = socket.socket(addr_info[0], socket.SOCK_STREAM)
            sock.settimeout(10)
            result = sock.connect_ex((ip, port))
            sock.close()
            
            if result == 0:
                print(f"✅ Socket connection successful to {ip}")
                break
            else:
                print(f"❌ Socket connection failed to {ip}")
    except Exception as e:
        print(f"❌ Socket test failed: {e}")
    
    # Test 3: Try psycopg2 connection
    print("\n3. Testing PostgreSQL connection...")
    try:
        conn = psycopg2.connect(database_url, connect_timeout=10)
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"✅ PostgreSQL connection successful!")
        print(f"   Version: {version[0]}")
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ PostgreSQL connection failed: {e}")
    
    # Test 4: Try with IPv6 preference
    print("\n4. Testing with IPv6 preference...")
    try:
        # Force IPv6 connection
        ipv6_url = database_url.replace(host, f"[2a05:d016:571:a411:582d:9018:b092:fdb8]")
        print(f"Trying IPv6 URL: {ipv6_url[:60]}...")
        
        conn = psycopg2.connect(ipv6_url, connect_timeout=10)
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"✅ IPv6 PostgreSQL connection successful!")
        print(f"   Version: {version[0]}")
        cursor.close()
        conn.close()
        
        # Update .env with IPv6 URL
        print("\n💾 Updating .env with IPv6 URL...")
        with open(".env", "r") as f:
            content = f.read()
        
        content = content.replace(database_url, ipv6_url)
        
        with open(".env", "w") as f:
            f.write(content)
        
        print("✅ .env updated with IPv6 URL")
        return True
        
    except Exception as e:
        print(f"❌ IPv6 connection failed: {e}")
    
    return False

if __name__ == "__main__":
    success = test_connection_methods()
    if success:
        print("\n🎉 Connection test passed! You can now run 'python init_db.py'")
    else:
        print("\n❌ All connection methods failed. Consider using Railway instead.")