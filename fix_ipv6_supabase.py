#!/usr/bin/env python3
"""
Fix IPv6 connectivity for Supabase PostgreSQL
This script implements multiple solutions to resolve IPv6 connectivity issues
"""

import socket
import subprocess
import sys
import os
from pathlib import Path

def check_ipv6_support():
    """Check if IPv6 is supported and enabled"""
    print("🔍 Checking IPv6 support...")
    
    try:
        # Try to create an IPv6 socket
        sock = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        sock.close()
        print("✅ IPv6 socket support: Available")
        return True
    except Exception as e:
        print(f"❌ IPv6 socket support: Not available ({e})")
        return False

def enable_ipv6_windows():
    """Enable IPv6 on Windows"""
    print("\n🔧 Attempting to enable IPv6 on Windows...")
    
    try:
        # Check current IPv6 status
        result = subprocess.run(['netsh', 'interface', 'ipv6', 'show', 'global'], 
                              capture_output=True, text=True, shell=True)
        print(f"Current IPv6 status:\n{result.stdout}")
        
        # Enable IPv6 if disabled
        print("Enabling IPv6...")
        enable_cmd = ['netsh', 'interface', 'ipv6', 'set', 'global', 'randomizeidentifiers=disabled']
        result = subprocess.run(enable_cmd, capture_output=True, text=True, shell=True)
        
        if result.returncode == 0:
            print("✅ IPv6 configuration updated")
        else:
            print(f"⚠️ IPv6 enable result: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Failed to enable IPv6: {e}")

def configure_dns_for_ipv6():
    """Configure DNS to handle IPv6 properly"""
    print("\n🌐 Configuring DNS for IPv6...")
    
    try:
        # Flush DNS cache
        print("Flushing DNS cache...")
        subprocess.run(['ipconfig', '/flushdns'], check=True, shell=True)
        
        # Test DNS resolution with different servers
        dns_servers = ['8.8.8.8', '1.1.1.1', '2001:4860:4860::8888']
        
        for dns in dns_servers:
            try:
                print(f"Testing DNS server: {dns}")
                result = subprocess.run(['nslookup', 'db.jklklqzhnlkpqlydpqro.supabase.co', dns], 
                                      capture_output=True, text=True, shell=True)
                if result.returncode == 0:
                    print(f"✅ DNS resolution works with {dns}")
                else:
                    print(f"❌ DNS resolution failed with {dns}")
            except:
                continue
                
    except Exception as e:
        print(f"❌ DNS configuration failed: {e}")

def test_direct_ipv6_connection():
    """Test direct connection to Supabase IPv6 address"""
    print("\n🔗 Testing direct IPv6 connection...")
    
    ipv6_addr = "2a05:d016:571:a411:582d:9018:b092:fdb8"
    port = 5432
    
    try:
        print(f"Connecting to [{ipv6_addr}]:{port}")
        
        # Create IPv6 socket
        sock = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        sock.settimeout(10)
        
        # Try to connect
        result = sock.connect_ex((ipv6_addr, port, 0, 0))
        sock.close()
        
        if result == 0:
            print("✅ Direct IPv6 connection successful!")
            return True
        else:
            print(f"❌ Direct IPv6 connection failed (error code: {result})")
            return False
            
    except Exception as e:
        print(f"❌ IPv6 connection test failed: {e}")
        return False

def create_ipv6_connection_string():
    """Create PostgreSQL connection string with IPv6 address"""
    print("\n📝 Creating IPv6 connection string...")
    
    ipv6_addr = "2a05:d016:571:a411:582d:9018:b092:fdb8"
    password = "Peekay1104"  # Your password
    
    # PostgreSQL IPv6 connection string format
    ipv6_url = f"postgresql://postgres:{password}@[{ipv6_addr}]:5432/postgres"
    
    print(f"IPv6 URL: {ipv6_url}")
    
    return ipv6_url

def update_env_with_ipv6():
    """Update .env file with IPv6 connection string"""
    print("\n💾 Updating .env file with IPv6 configuration...")
    
    try:
        ipv6_url = create_ipv6_connection_string()
        
        # Read current .env
        env_file = Path(".env")
        if env_file.exists():
            with open(env_file, "r") as f:
                content = f.read()
        else:
            content = ""
        
        # Replace DATABASE_URL
        if "DATABASE_URL=" in content:
            lines = content.split('\n')
            new_lines = []
            for line in lines:
                if line.startswith('DATABASE_URL='):
                    new_lines.append(f"DATABASE_URL='{ipv6_url}'")
                else:
                    new_lines.append(line)
            content = '\n'.join(new_lines)
        else:
            content += f"\nDATABASE_URL='{ipv6_url}'\n"
        
        # Write updated content
        with open(env_file, "w") as f:
            f.write(content)
        
        print("✅ .env file updated with IPv6 URL")
        return True
        
    except Exception as e:
        print(f"❌ Failed to update .env: {e}")
        return False

def test_postgresql_connection():
    """Test PostgreSQL connection with IPv6"""
    print("\n🐘 Testing PostgreSQL connection...")
    
    try:
        import psycopg2
        
        ipv6_url = create_ipv6_connection_string()
        
        print("Attempting connection...")
        conn = psycopg2.connect(ipv6_url, connect_timeout=15)
        cursor = conn.cursor()
        
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"✅ PostgreSQL connection successful!")
        print(f"   Server version: {version[0][:50]}...")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ PostgreSQL connection failed: {e}")
        return False

def configure_python_ipv6():
    """Configure Python for better IPv6 support"""
    print("\n🐍 Configuring Python for IPv6...")
    
    try:
        # Test if Python can handle IPv6
        test_host = "ipv6.google.com"
        
        print(f"Testing IPv6 resolution for {test_host}...")
        addresses = socket.getaddrinfo(test_host, 80, socket.AF_INET6)
        
        if addresses:
            print("✅ Python IPv6 resolution works")
            return True
        else:
            print("❌ Python IPv6 resolution failed")
            return False
            
    except Exception as e:
        print(f"❌ Python IPv6 test failed: {e}")
        return False

def main():
    """Main function to fix IPv6 connectivity"""
    print("🚀 Supabase IPv6 Connectivity Fix")
    print("=" * 50)
    
    # Step 1: Check IPv6 support
    ipv6_supported = check_ipv6_support()
    
    # Step 2: Enable IPv6 on Windows
    if ipv6_supported:
        enable_ipv6_windows()
    
    # Step 3: Configure DNS
    configure_dns_for_ipv6()
    
    # Step 4: Test Python IPv6
    python_ipv6_ok = configure_python_ipv6()
    
    # Step 5: Test direct connection
    direct_connection_ok = test_direct_ipv6_connection()
    
    # Step 6: Update .env file
    if direct_connection_ok:
        env_updated = update_env_with_ipv6()
        
        # Step 7: Test PostgreSQL connection
        if env_updated:
            pg_connection_ok = test_postgresql_connection()
            
            if pg_connection_ok:
                print("\n🎉 SUCCESS! IPv6 connectivity fixed!")
                print("✅ You can now run: python init_db.py")
                print("✅ Then start the app: python main.py")
                return True
    
    print("\n❌ IPv6 connectivity fix failed")
    print("🔄 Alternative solutions:")
    print("   1. Use Railway PostgreSQL instead")
    print("   2. Try using a VPN with IPv6 support")
    print("   3. Contact your ISP about IPv6 connectivity")
    print("   4. Use the IPv4 pooler if Supabase provides one")
    
    return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)