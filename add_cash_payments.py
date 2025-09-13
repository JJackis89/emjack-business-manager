#!/usr/bin/env python3
"""
Add payment records for existing cash sales
"""

from database import get_db
from models import Sale, Payment
from datetime import datetime

def add_payments_for_existing_cash_sales():
    """Add payment records for all existing cash sales that don't have payments"""
    db = next(get_db())
    
    try:
        print("🔍 Finding existing cash sales without payment records...")
        
        # Get all cash sales (is_credit = False)
        cash_sales = db.query(Sale).filter(Sale.is_credit == False).all()
        
        print(f"Found {len(cash_sales)} cash sales")
        
        added_payments = 0
        for sale in cash_sales:
            # Check if payment already exists for this sale
            existing_payment = db.query(Payment).filter(Payment.sale_id == sale.id).first()
            
            if not existing_payment:
                # Create payment record for this cash sale
                payment = Payment(
                    client_id=sale.client_id,
                    sale_id=sale.id,
                    amount_paid=sale.total_amount,
                    date_time=sale.date_time,  # Use same date as sale
                    notes="Cash payment received at time of sale (auto-added)"
                )
                
                db.add(payment)
                print(f"➕ Added payment for Sale #{sale.invoice_number} - ₵{sale.total_amount}")
                added_payments += 1
            else:
                print(f"✅ Sale #{sale.invoice_number} already has payment record")
        
        # Commit all changes
        db.commit()
        print(f"\n🎉 Successfully added {added_payments} payment records!")
        
        # Show summary
        print("\n📊 Payment Summary:")
        all_payments = db.query(Payment).all()
        total_payments = sum(p.amount_paid for p in all_payments)
        print(f"Total payments in system: {len(all_payments)}")
        print(f"Total payment amount: ₵{total_payments:,.2f}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("💰 Adding payment records for existing cash sales...")
    add_payments_for_existing_cash_sales()
    print("✨ Complete!")