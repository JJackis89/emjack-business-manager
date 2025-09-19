#!/usr/bin/env python3
"""
Test script to verify outstanding balance calculations
"""

from database import SessionLocal
from services import get_outstanding_balances
from models import Client, Sale, Payment

def test_outstanding_balances():
    """Test and display outstanding balance calculations"""
    print("🧮 Testing Outstanding Balance Calculations")
    print("=" * 50)
    
    db = SessionLocal()
    
    try:
        # Get outstanding balances using the new logic
        balances = get_outstanding_balances(db)
        
        print(f"Found {len(balances)} clients with outstanding balances:\n")
        
        for balance in balances:
            print(f"Client: {balance.client_name}")
            print(f"  📞 Phone: {balance.phone}")
            print(f"  💰 Total Credit Sales: ¢{balance.total_sales:,.2f}")
            print(f"  💳 Total Payments: ¢{balance.total_payments:,.2f}")
            print(f"  ⚠️  Outstanding Balance: ¢{balance.outstanding_balance:,.2f}")
            print(f"  ✅ Calculation: {balance.total_sales} - {balance.total_payments} = {balance.outstanding_balance}")
            print()
            
            # Verify the calculation manually
            manual_calc = balance.total_sales - balance.total_payments
            if abs(manual_calc - balance.outstanding_balance) < 0.01:
                print(f"  ✅ Math checks out!")
            else:
                print(f"  ❌ Math error! Expected: {manual_calc}, Got: {balance.outstanding_balance}")
            print("-" * 40)
        
        # Let's also check individual client data for debugging
        print("\n🔍 Detailed Client Analysis:")
        print("=" * 50)
        
        for balance in balances[:2]:  # Just check first 2 clients
            client_id = balance.client_id
            client = db.query(Client).filter(Client.id == client_id).first()
            
            print(f"\nClient: {client.name} (ID: {client_id})")
            
            # Get all sales for this client
            all_sales = db.query(Sale).filter(Sale.client_id == client_id).all()
            credit_sales = [s for s in all_sales if s.is_credit]
            cash_sales = [s for s in all_sales if not s.is_credit]
            
            print(f"  All Sales: {len(all_sales)}")
            print(f"  Credit Sales: {len(credit_sales)}")
            print(f"  Cash Sales: {len(cash_sales)}")
            
            if credit_sales:
                print("  Credit Sales Details:")
                total_credit = 0
                for sale in credit_sales:
                    print(f"    - Sale ID {sale.id}: {sale.product_name} = ¢{sale.total_amount}")
                    total_credit += sale.total_amount
                print(f"    Total Credit Sales: ¢{total_credit}")
            
            # Get payments for credit sales only
            credit_sale_ids = [s.id for s in credit_sales]
            payments = db.query(Payment).filter(Payment.sale_id.in_(credit_sale_ids)).all()
            
            if payments:
                print(f"  Payments on Credit Sales: {len(payments)}")
                total_payments = 0
                for payment in payments:
                    print(f"    - Payment ID {payment.id}: ¢{payment.amount_paid} for Sale {payment.sale_id}")
                    total_payments += payment.amount_paid
                print(f"    Total Payments on Credit: ¢{total_payments}")
            else:
                print("  No payments found for credit sales")
            
            print(f"  Outstanding: ¢{total_credit - total_payments if 'total_credit' in locals() and 'total_payments' in locals() else 0}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

if __name__ == "__main__":
    test_outstanding_balances()