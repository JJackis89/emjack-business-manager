#!/usr/bin/env python3
"""
Database initialization script for Business Manager
This script creates sample data for testing the application
"""

import os
import sys
from decimal import Decimal
from datetime import datetime, timedelta
import random

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, engine
from models import Base, Client, Sale, Payment, Inventory

def create_tables():
    """Create all database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created successfully")

def clear_existing_data():
    """Clear existing data from all tables"""
    db = SessionLocal()
    try:
        print("Clearing existing data...")
        db.query(Payment).delete()
        db.query(Sale).delete()
        db.query(Client).delete()
        db.query(Inventory).delete()
        db.commit()
        print("✓ Existing data cleared")
    except Exception as e:
        print(f"Error clearing data: {e}")
        db.rollback()
    finally:
        db.close()

def create_sample_clients():
    """Create sample clients"""
    db = SessionLocal()
    try:
        print("Creating sample clients...")
        
        clients_data = [
            {
                "name": "Kwame Asante",
                "phone": "+233244123456",
                "address": "Osu, Accra"
            },
            {
                "name": "Ama Serwaa",
                "phone": "+233551234567",
                "address": "Kumasi, Ashanti Region"
            },
            {
                "name": "Kofi Mensah",
                "phone": "+233201234567",
                "address": "Tema, Greater Accra"
            },
            {
                "name": "Adwoa Boateng",
                "phone": "+233244987654",
                "address": "Cape Coast, Central Region"
            },
            {
                "name": "Kwaku Owusu",
                "phone": "+233551987654",
                "address": "Takoradi, Western Region"
            },
            {
                "name": "Efua Asiedu",
                "phone": "+233201987654",
                "address": "Ho, Volta Region"
            },
            {
                "name": "Yaw Adjei",
                "phone": "+233244555666",
                "address": "Sunyani, Brong Ahafo"
            },
            {
                "name": "Akosua Darko",
                "phone": "+233551777888",
                "address": "Tamale, Northern Region"
            }
        ]
        
        for client_data in clients_data:
            client = Client(**client_data)
            db.add(client)
        
        db.commit()
        print(f"✓ Created {len(clients_data)} sample clients")
        
    except Exception as e:
        print(f"Error creating clients: {e}")
        db.rollback()
    finally:
        db.close()

def create_sample_inventory():
    """Create sample inventory items"""
    db = SessionLocal()
    try:
        print("Creating sample inventory...")
        
        inventory_data = [
            {
                "product_name": "Rice (50kg bag)",
                "stock_quantity": 25,
                "unit_price": Decimal("180.00"),
                "description": "Premium quality imported rice"
            },
            {
                "product_name": "Cooking Oil (5L)",
                "stock_quantity": 40,
                "unit_price": Decimal("65.00"),
                "description": "Sunflower cooking oil"
            },
            {
                "product_name": "Sugar (1kg)",
                "stock_quantity": 60,
                "unit_price": Decimal("8.50"),
                "description": "Refined white sugar"
            },
            {
                "product_name": "Tomato Paste (400g)",
                "stock_quantity": 80,
                "unit_price": Decimal("4.20"),
                "description": "Concentrated tomato paste"
            },
            {
                "product_name": "Milk Powder (400g)",
                "stock_quantity": 30,
                "unit_price": Decimal("28.00"),
                "description": "Full cream milk powder"
            },
            {
                "product_name": "Bread (Loaf)",
                "stock_quantity": 15,
                "unit_price": Decimal("6.00"),
                "description": "Fresh white bread"
            },
            {
                "product_name": "Eggs (Crate)",
                "stock_quantity": 12,
                "unit_price": Decimal("45.00"),
                "description": "Fresh chicken eggs - 30 pieces"
            },
            {
                "product_name": "Soap (Bar)",
                "stock_quantity": 100,
                "unit_price": Decimal("3.50"),
                "description": "Multipurpose bathing soap"
            },
            {
                "product_name": "Detergent (1kg)",
                "stock_quantity": 35,
                "unit_price": Decimal("12.00"),
                "description": "Washing powder detergent"
            },
            {
                "product_name": "Soft Drinks (Bottle)",
                "stock_quantity": 48,
                "unit_price": Decimal("5.00"),
                "description": "Assorted soft drinks 500ml"
            }
        ]
        
        for item_data in inventory_data:
            item = Inventory(**item_data)
            db.add(item)
        
        db.commit()
        print(f"✓ Created {len(inventory_data)} inventory items")
        
    except Exception as e:
        print(f"Error creating inventory: {e}")
        db.rollback()
    finally:
        db.close()

def create_sample_sales():
    """Create sample sales transactions"""
    db = SessionLocal()
    try:
        print("Creating sample sales...")
        
        # Get all clients and inventory items
        clients = db.query(Client).all()
        inventory_items = db.query(Inventory).all()
        
        if not clients or not inventory_items:
            print("No clients or inventory items found. Please create them first.")
            return
        
        sales_count = 0
        
        # Create sales for the past 30 days
        for i in range(30):
            sale_date = datetime.now() - timedelta(days=i)
            
            # Create 1-3 random sales per day
            daily_sales = random.randint(1, 3)
            
            for _ in range(daily_sales):
                client = random.choice(clients)
                item = random.choice(inventory_items)
                
                # Random quantity (1-5)
                quantity = random.randint(1, min(5, item.stock_quantity))
                
                if quantity <= 0:
                    continue
                
                # Random chance for credit sale (30%)
                is_credit = random.random() < 0.3
                
                # Create the sale
                total_amount = quantity * item.unit_price
                
                sale = Sale(
                    client_id=client.id,
                    product_name=item.product_name,
                    quantity=quantity,
                    unit_price=item.unit_price,
                    total_amount=total_amount,
                    is_credit=is_credit,
                    date=sale_date
                )
                
                db.add(sale)
                
                # Update inventory
                item.stock_quantity -= quantity
                
                sales_count += 1
        
        db.commit()
        print(f"✓ Created {sales_count} sample sales")
        
    except Exception as e:
        print(f"Error creating sales: {e}")
        db.rollback()
    finally:
        db.close()

def create_sample_payments():
    """Create sample payments for credit sales"""
    db = SessionLocal()
    try:
        print("Creating sample payments...")
        
        # Get all credit sales
        credit_sales = db.query(Sale).filter(Sale.is_credit == True).all()
        
        payments_count = 0
        
        for sale in credit_sales:
            # 70% chance of having some payment
            if random.random() < 0.7:
                # Random payment amount (20% to 100% of sale amount)
                payment_percentage = random.uniform(0.2, 1.0)
                payment_amount = sale.total_amount * Decimal(str(payment_percentage))
                payment_amount = payment_amount.quantize(Decimal('0.01'))
                
                # Payment date between sale date and now
                days_after_sale = random.randint(1, min(10, (datetime.now() - sale.date).days))
                payment_date = sale.date + timedelta(days=days_after_sale)
                
                payment = Payment(
                    client_id=sale.client_id,
                    sale_id=sale.id,
                    amount_paid=payment_amount,
                    date_paid=payment_date,
                    notes=f"Partial payment for invoice {sale.invoice_number}"
                )
                
                db.add(payment)
                payments_count += 1
        
        db.commit()
        print(f"✓ Created {payments_count} sample payments")
        
    except Exception as e:
        print(f"Error creating payments: {e}")
        db.rollback()
    finally:
        db.close()

def main():
    """Main function to initialize the database with sample data"""
    print("🚀 Initializing Business Manager Database...")
    print("=" * 50)
    
    try:
        # Create tables
        create_tables()
        
        # Clear existing data
        clear_existing_data()
        
        # Create sample data
        create_sample_clients()
        create_sample_inventory()
        create_sample_sales()
        create_sample_payments()
        
        print("=" * 50)
        print("✅ Database initialization completed successfully!")
        print("\nSample data created:")
        print("- 8 clients")
        print("- 10 inventory items")
        print("- ~60-90 sales transactions")
        print("- Payments for 70% of credit sales")
        print("\nYou can now run the application with: python main.py")
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()