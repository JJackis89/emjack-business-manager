#!/usr/bin/env python3
"""
Alternative Supabase Connection Methods
Try different connection approaches when IPv6 doesn't work
"""

import socket
import psycopg2
import subprocess
import time

def try_ipv4_resolution():
    """Try to find IPv4 address for Supabase"""
    print("🔍 Searching for IPv4 alternatives...")
    
    hostname = "db.jklklqzhnlkpqlydpqro.supabase.co"
    
    try:
        # Try different DNS servers to see if any return IPv4
        dns_servers = [
            "8.8.8.8", "8.8.4.4",      # Google DNS
            "1.1.1.1", "1.0.0.1",      # Cloudflare
            "208.67.222.222",           # OpenDNS
            "94.140.14.14"              # AdGuard
        ]
        
        for dns in dns_servers:
            print(f"Trying DNS server: {dns}")
            try:
                result = subprocess.run(
                    ['nslookup', hostname, dns], 
                    capture_output=True, text=True, shell=True, timeout=10
                )
                
                if result.returncode == 0:
                    lines = result.stdout.split('\n')
                    for line in lines:
                        if 'Address:' in line and '.' in line and '::' not in line:
                            # Found IPv4 address
                            ipv4 = line.split('Address:')[1].strip()
                            if ipv4.count('.') == 3:  # Valid IPv4 format
                                print(f"✅ Found IPv4 address: {ipv4}")
                                return ipv4
            except subprocess.TimeoutExpired:
                print(f"⏰ Timeout with {dns}")
                continue
            except Exception as e:
                print(f"❌ Error with {dns}: {e}")
                continue
        
        print("❌ No IPv4 address found")
        return None
        
    except Exception as e:
        print(f"❌ IPv4 resolution failed: {e}")
        return None

def try_connection_pooler():
    """Try Supabase connection pooler which might support IPv4"""
    print("\n🔗 Trying Supabase connection pooler...")
    
    # Supabase connection pooler uses port 6543 and might have different routing
    pooler_hosts = [
        "db.jklklqzhnlkpqlydpqro.supabase.co",  # Standard port 6543
        "aws-0-us-east-1.pooler.supabase.com",  # Generic pooler
        "aws-0-us-west-1.pooler.supabase.com"   # Alternative region
    ]
    
    password = "Peekay1104"
    
    for host in pooler_hosts:
        for port in [6543, 5432]:
            try:
                print(f"Trying {host}:{port}")
                
                conn_str = f"postgresql://postgres:{password}@{host}:{port}/postgres"
                
                conn = psycopg2.connect(conn_str, connect_timeout=10)
                cursor = conn.cursor()
                cursor.execute("SELECT version();")
                version = cursor.fetchone()
                
                print(f"✅ Connection successful!")
                print(f"   Host: {host}:{port}")
                print(f"   Version: {version[0][:50]}...")
                
                cursor.close()
                conn.close()
                return conn_str
                
            except Exception as e:
                print(f"❌ Failed {host}:{port} - {e}")
                continue
    
    return None

def try_tunneling_solutions():
    """Suggest tunneling solutions for IPv6 connectivity"""
    print("\n🚇 IPv6 Tunneling Solutions:")
    print("=" * 40)
    
    solutions = [
        {
            "name": "Cloudflare WARP",
            "description": "Free VPN service that provides IPv6 connectivity",
            "steps": [
                "1. Download Cloudflare WARP from https://1.1.1.1/",
                "2. Install and enable WARP",
                "3. Test connection again"
            ]
        },
        {
            "name": "Teredo Tunneling",
            "description": "Windows built-in IPv6 over IPv4 tunnel",
            "steps": [
                "1. Run as Administrator: netsh interface teredo set state enabled",
                "2. Test with: netsh interface teredo show state",
                "3. Retry connection"
            ]
        },
        {
            "name": "Hurricane Electric Tunnel",
            "description": "Free IPv6 tunnel broker",
            "steps": [
                "1. Sign up at https://tunnelbroker.net/",
                "2. Create a tunnel",
                "3. Configure Windows IPv6 routing"
            ]
        }
    ]
    
    for solution in solutions:
        print(f"\n📌 {solution['name']}")
        print(f"   {solution['description']}")
        for step in solution['steps']:
            print(f"   {step}")

def enable_teredo_tunnel():
    """Enable Windows Teredo IPv6 tunneling"""
    print("\n🚇 Enabling Teredo IPv6 tunnel...")
    
    try:
        # Check current Teredo state
        result = subprocess.run(
            ['netsh', 'interface', 'teredo', 'show', 'state'],
            capture_output=True, text=True, shell=True
        )
        print(f"Current Teredo state:\n{result.stdout}")
        
        # Enable Teredo
        print("Enabling Teredo tunnel...")
        result = subprocess.run(
            ['netsh', 'interface', 'teredo', 'set', 'state', 'enabled'],
            capture_output=True, text=True, shell=True
        )
        
        if result.returncode == 0:
            print("✅ Teredo tunnel enabled")
            
            # Wait for tunnel to establish
            print("Waiting for tunnel to establish...")
            time.sleep(5)
            
            # Check new state
            result = subprocess.run(
                ['netsh', 'interface', 'teredo', 'show', 'state'],
                capture_output=True, text=True, shell=True
            )
            print(f"New Teredo state:\n{result.stdout}")
            
            return True
        else:
            print(f"❌ Failed to enable Teredo: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Teredo setup failed: {e}")
        return False

def test_supabase_after_tunnel():
    """Test Supabase connection after enabling tunneling"""
    print("\n🧪 Testing Supabase connection with tunnel...")
    
    try:
        ipv6_url = "postgresql://postgres:Peekay1104@[2a05:d016:571:a411:582d:9018:b092:fdb8]:5432/postgres"
        
        conn = psycopg2.connect(ipv6_url, connect_timeout=15)
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        
        print("✅ Supabase connection successful with tunnel!")
        print(f"   Version: {version[0][:50]}...")
        
        cursor.close()
        conn.close()
        
        # Update .env file
        update_env_with_working_url(ipv6_url)
        return True
        
    except Exception as e:
        print(f"❌ Supabase connection still failed: {e}")
        return False

def update_env_with_working_url(url):
    """Update .env file with working URL"""
    try:
        with open(".env", "r") as f:
            content = f.read()
        
        # Replace DATABASE_URL
        lines = content.split('\n')
        new_lines = []
        for line in lines:
            if line.startswith('DATABASE_URL='):
                new_lines.append(f"DATABASE_URL='{url}'")
            else:
                new_lines.append(line)
        
        with open(".env", "w") as f:
            f.write('\n'.join(new_lines))
        
        print("✅ .env file updated with working URL")
        
    except Exception as e:
        print(f"❌ Failed to update .env: {e}")

def main():
    """Main function to try alternative connection methods"""
    print("🔄 Supabase Alternative Connection Methods")
    print("=" * 50)
    
    # Method 1: Try to find IPv4 address
    ipv4_addr = try_ipv4_resolution()
    if ipv4_addr:
        try:
            ipv4_url = f"postgresql://postgres:Peekay1104@{ipv4_addr}:5432/postgres"
            conn = psycopg2.connect(ipv4_url, connect_timeout=10)
            conn.close()
            print("✅ IPv4 connection successful!")
            update_env_with_working_url(ipv4_url)
            return True
        except Exception as e:
            print(f"❌ IPv4 connection failed: {e}")
    
    # Method 2: Try connection pooler
    pooler_url = try_connection_pooler()
    if pooler_url:
        update_env_with_working_url(pooler_url)
        return True
    
    # Method 3: Enable Teredo tunnel
    print("\n🚇 Trying IPv6 tunneling solutions...")
    if enable_teredo_tunnel():
        if test_supabase_after_tunnel():
            return True
    
    # Method 4: Show manual solutions
    try_tunneling_solutions()
    
    print("\n❌ All automatic fixes failed")
    print("🔄 Manual steps to try:")
    print("   1. Install Cloudflare WARP (recommended)")
    print("   2. Use Railway PostgreSQL instead")
    print("   3. Contact your ISP about IPv6 support")
    
    return False

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🎉 Connection established! Run 'python init_db.py' next")
        else:
            print("\n❌ Could not establish connection")
    except Exception as e:
        print(f"\n❌ Error: {e}")