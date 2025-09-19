#!/usr/bin/env python3
"""
Database backup utility for Emjack Business Manager
Creates timestamped backups of all business data
"""

import json
import os
from datetime import datetime
from database import SessionLocal
from models import Client, Sale, Payment, Inventory

def create_backup():
    """Create a complete backup of all business data"""
    db = SessionLocal()
    
    try:
        # Create backups directory if it doesn't exist
        backup_dir = "backups"
        os.makedirs(backup_dir, exist_ok=True)
        
        # Generate timestamp for backup file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"{backup_dir}/backup_{timestamp}.json"
        
        # Collect all data
        backup_data = {
            "timestamp": timestamp,
            "clients": [],
            "sales": [],
            "payments": [],
            "inventory": []
        }
        
        # Backup clients
        clients = db.query(Client).all()
        for client in clients:
            backup_data["clients"].append({
                "id": client.id,
                "name": client.name,
                "phone": client.phone,
                "address": client.address,
                "created_at": client.created_at.isoformat() if client.created_at else None
            })
        
        # Backup sales
        sales = db.query(Sale).all()
        for sale in sales:
            backup_data["sales"].append({
                "id": sale.id,
                "invoice_number": sale.invoice_number,
                "client_id": sale.client_id,
                "product_name": sale.product_name,
                "quantity": sale.quantity,
                "unit_price": float(sale.unit_price),
                "total_amount": float(sale.total_amount),
                "date_time": sale.date_time.isoformat(),
                "is_credit": sale.is_credit,
                "is_fully_paid": sale.is_fully_paid,
                "created_at": sale.created_at.isoformat() if sale.created_at else None
            })
        
        # Backup payments
        payments = db.query(Payment).all()
        for payment in payments:
            backup_data["payments"].append({
                "id": payment.id,
                "sale_id": payment.sale_id,
                "amount": float(payment.amount),
                "payment_date": payment.payment_date.isoformat(),
                "created_at": payment.created_at.isoformat() if payment.created_at else None
            })
        
        # Backup inventory
        inventory = db.query(Inventory).all()
        for item in inventory:
            backup_data["inventory"].append({
                "id": item.id,
                "product_name": item.product_name,
                "stock_quantity": item.stock_quantity,
                "unit_price": float(item.unit_price),
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "updated_at": item.updated_at.isoformat() if item.updated_at else None
            })
        
        # Write backup file
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(backup_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Backup created successfully: {backup_file}")
        print(f"📊 Backup contains:")
        print(f"   - {len(backup_data['clients'])} clients")
        print(f"   - {len(backup_data['sales'])} sales")
        print(f"   - {len(backup_data['payments'])} payments")
        print(f"   - {len(backup_data['inventory'])} inventory items")
        
        return backup_file
        
    except Exception as e:
        print(f"❌ Backup failed: {e}")
        return None
    finally:
        db.close()

def restore_from_backup(backup_file):
    """Restore data from a backup file"""
    if not os.path.exists(backup_file):
        print(f"❌ Backup file not found: {backup_file}")
        return False
    
    db = SessionLocal()
    
    try:
        with open(backup_file, 'r', encoding='utf-8') as f:
            backup_data = json.load(f)
        
        print(f"🔄 Restoring from backup: {backup_file}")
        
        # Clear existing data first
        db.query(Payment).delete()
        db.query(Sale).delete()
        db.query(Client).delete()
        db.query(Inventory).delete()
        db.commit()
        
        # Restore clients
        for client_data in backup_data["clients"]:
            client = Client(
                name=client_data["name"],
                phone=client_data["phone"],
                address=client_data["address"]
            )
            db.add(client)
        db.commit()
        
        # Restore inventory
        for item_data in backup_data["inventory"]:
            item = Inventory(
                product_name=item_data["product_name"],
                stock_quantity=item_data["stock_quantity"],
                unit_price=item_data["unit_price"]
            )
            db.add(item)
        db.commit()
        
        # Restore sales
        for sale_data in backup_data["sales"]:
            sale = Sale(
                invoice_number=sale_data["invoice_number"],
                client_id=sale_data["client_id"],
                product_name=sale_data["product_name"],
                quantity=sale_data["quantity"],
                unit_price=sale_data["unit_price"],
                total_amount=sale_data["total_amount"],
                date_time=datetime.fromisoformat(sale_data["date_time"]),
                is_credit=sale_data["is_credit"],
                is_fully_paid=sale_data["is_fully_paid"]
            )
            db.add(sale)
        db.commit()
        
        # Restore payments
        for payment_data in backup_data["payments"]:
            payment = Payment(
                sale_id=payment_data["sale_id"],
                amount=payment_data["amount"],
                payment_date=datetime.fromisoformat(payment_data["payment_date"])
            )
            db.add(payment)
        db.commit()
        
        print(f"✅ Data restored successfully!")
        print(f"📊 Restored:")
        print(f"   - {len(backup_data['clients'])} clients")
        print(f"   - {len(backup_data['sales'])} sales")
        print(f"   - {len(backup_data['payments'])} payments")
        print(f"   - {len(backup_data['inventory'])} inventory items")
        
        return True
        
    except Exception as e:
        print(f"❌ Restore failed: {e}")
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "restore" and len(sys.argv) > 2:
            restore_from_backup(sys.argv[2])
        else:
            print("Usage: python backup.py [restore backup_file.json]")
    else:
        create_backup()