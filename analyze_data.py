#!/usr/bin/env python3
"""
Diagnostic script to analyze payment and sales data
"""

from database import SessionLocal
from models import Client, Sale, Payment
from decimal import Decimal

def analyze_client_data():
    """Analyze client data to understand the payment/sales relationship"""
    print("🔍 Client Data Analysis")
    print("=" * 60)
    
    db = SessionLocal()
    
    try:
        # Focus on clients with outstanding balances
        clients_with_balances = ['test', 'yyh']
        
        for client_name in clients_with_balances:
            client = db.query(Client).filter(Client.name == client_name).first()
            if not client:
                print(f"❌ Client '{client_name}' not found")
                continue
                
            print(f"\n📋 CLIENT: {client.name} (ID: {client.id})")
            print(f"📞 Phone: {client.phone}")
            print("-" * 40)
            
            # Get all sales for this client
            all_sales = db.query(Sale).filter(Sale.client_id == client.id).all()
            credit_sales = [s for s in all_sales if s.is_credit]
            cash_sales = [s for s in all_sales if not s.is_credit]
            
            print(f"📊 SALES SUMMARY:")
            print(f"   Total Sales: {len(all_sales)}")
            print(f"   Credit Sales: {len(credit_sales)}")
            print(f"   Cash Sales: {len(cash_sales)}")
            
            # Credit sales details
            total_credit_amount = Decimal('0')
            if credit_sales:
                print(f"\n💳 CREDIT SALES:")
                for i, sale in enumerate(credit_sales, 1):
                    print(f"   {i}. Sale ID {sale.id}: {sale.product_name}")
                    print(f"      Amount: ¢{sale.total_amount}")
                    print(f"      Date: {sale.date_time}")
                    total_credit_amount += sale.total_amount
                print(f"   📊 Total Credit Sales: ¢{total_credit_amount}")
            
            # All payments for this client
            all_payments = db.query(Payment).filter(Payment.client_id == client.id).all()
            total_payments = Decimal('0')
            
            if all_payments:
                print(f"\n💰 ALL PAYMENTS:")
                for i, payment in enumerate(all_payments, 1):
                    print(f"   {i}. Payment ID {payment.id}: ¢{payment.amount_paid}")
                    print(f"      Date: {payment.date_time}")
                    print(f"      Sale ID: {payment.sale_id or 'General Payment'}")
                    print(f"      Notes: {payment.notes or 'No notes'}")
                    total_payments += payment.amount_paid
                print(f"   📊 Total Payments: ¢{total_payments}")
            else:
                print(f"\n💰 PAYMENTS: None found")
            
            # Calculate outstanding balance
            outstanding = total_credit_amount - total_payments
            
            print(f"\n🧮 CALCULATION:")
            print(f"   Credit Sales: ¢{total_credit_amount}")
            print(f"   Total Payments: ¢{total_payments}")
            print(f"   Outstanding: ¢{outstanding}")
            
            # Check if this matches what the system shows
            print(f"\n🎯 EXPECTED RESULT:")
            if outstanding > 0:
                print(f"   ✅ Should show outstanding balance: ¢{outstanding}")
            else:
                print(f"   ✅ Should NOT appear in outstanding balances")
            
            print("\n" + "=" * 60)
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

if __name__ == "__main__":
    analyze_client_data()