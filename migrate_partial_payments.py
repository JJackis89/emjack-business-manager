#!/usr/bin/env python3
"""
Migration: Add is_fully_paid field to sales table and calculate payment status
"""

from database import get_db, engine
from models import Sale, Payment
from sqlalchemy import text

def migrate_add_is_fully_paid():
    """Add is_fully_paid column to sales table and update payment status"""
    
    # Add the new column
    print("🔧 Adding is_fully_paid column to sales table...")
    
    try:
        with engine.connect() as conn:
            # Add the column with default value
            conn.execute(text("ALTER TABLE sales ADD COLUMN is_fully_paid BOOLEAN DEFAULT FALSE"))
            print("✅ Column added successfully")
    except Exception as e:
        if "already exists" in str(e) or "duplicate column" in str(e).lower():
            print("✅ Column already exists")
        else:
            print(f"❌ Error adding column: {e}")
            return
    
    # Update payment status for existing sales
    print("\n💰 Calculating payment status for existing sales...")
    
    db = next(get_db())
    try:
        # Get all sales
        sales = db.query(Sale).all()
        updated_count = 0
        
        for sale in sales:
            # Calculate total payments for this sale
            payments = db.query(Payment).filter(Payment.sale_id == sale.id).all()
            total_paid = sum(payment.amount_paid for payment in payments)
            
            # Determine if fully paid
            is_fully_paid = total_paid >= sale.total_amount
            
            # Update the sale
            sale.is_fully_paid = is_fully_paid
            
            # Log the update
            status = "FULLY PAID" if is_fully_paid else "PARTIAL/UNPAID"
            print(f"📋 Sale {sale.invoice_number}: ₵{sale.total_amount} | Paid: ₵{total_paid} | Status: {status}")
            updated_count += 1
        
        # Commit all changes
        db.commit()
        print(f"\n✅ Updated payment status for {updated_count} sales")
        
        # Show summary
        fully_paid_count = db.query(Sale).filter(Sale.is_fully_paid == True).count()
        partial_paid_count = db.query(Sale).filter(Sale.is_fully_paid == False).count()
        
        print(f"\n📊 Payment Status Summary:")
        print(f"   Fully Paid Sales: {fully_paid_count}")
        print(f"   Partial/Unpaid Sales: {partial_paid_count}")
        print(f"   Total Sales: {fully_paid_count + partial_paid_count}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error updating payment status: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 Migrating Sales table to support partial payments...")
    migrate_add_is_fully_paid()
    print("✨ Migration complete!")