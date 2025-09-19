from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, case
from typing import List, Optional
from datetime import datetime, date
from decimal import Decimal
import os
from jinja2 import Environment, FileSystemLoader
# from weasyprint import HTML, CSS  # Commented out due to Windows dependency issues
import tempfile

from models import Client, Sale, Payment, Inventory
from schemas import (
    ClientCreate, ClientUpdate, SaleCreate, PaymentCreate, 
    InventoryCreate, InventoryUpdate, OutstandingBalance, 
    SalesSummary, TopCustomer
)

# Client CRUD operations
def create_client(db: Session, client: ClientCreate):
    db_client = Client(**client.dict())
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client

def get_clients(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Client).offset(skip).limit(limit).all()

def get_client(db: Session, client_id: int):
    return db.query(Client).filter(Client.id == client_id).first()

def update_client(db: Session, client_id: int, client: ClientUpdate):
    db_client = db.query(Client).filter(Client.id == client_id).first()
    if db_client:
        update_data = client.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_client, field, value)
        db.commit()
        db.refresh(db_client)
    return db_client

def delete_client(db: Session, client_id: int):
    db_client = db.query(Client).filter(Client.id == client_id).first()
    if not db_client:
        return False
    
    # Check if client has any sales
    sales_count = db.query(Sale).filter(Sale.client_id == client_id).count()
    if sales_count > 0:
        raise ValueError(f"Cannot delete client. Client has {sales_count} sales records. Delete sales first.")
    
    # Check if client has any payments
    payments_count = db.query(Payment).filter(Payment.client_id == client_id).count()
    if payments_count > 0:
        raise ValueError(f"Cannot delete client. Client has {payments_count} payment records. Delete payments first.")
    
    # Safe to delete
    db.delete(db_client)
    db.commit()
    return True

# Sale CRUD operations
def create_sale(db: Session, sale: SaleCreate):
    # Find or create client based on name
    client = db.query(Client).filter(Client.name == sale.client_name).first()
    if not client:
        # Create new client with provided information
        client = Client(
            name=sale.client_name,
            phone=sale.client_phone or "",  # Use provided phone or empty string
            address=sale.client_address or ""  # Use provided address or empty string
        )
        db.add(client)
        db.flush()  # Get the client ID without committing yet
    else:
        # Update existing client with new phone/address if provided
        if sale.client_phone and sale.client_phone.strip():
            client.phone = sale.client_phone.strip()
        if sale.client_address and sale.client_address.strip():
            client.address = sale.client_address.strip()
    
    # Check if inventory item exists and has sufficient stock
    inventory_item = db.query(Inventory).filter(Inventory.product_name == sale.product_name).first()
    if not inventory_item:
        raise ValueError(f"Product '{sale.product_name}' not found in inventory")
    
    if inventory_item.stock_quantity < sale.quantity:
        raise ValueError(f"Insufficient stock. Available: {inventory_item.stock_quantity}, Requested: {sale.quantity}")
    
    # Calculate total amount
    total_amount = sale.quantity * sale.unit_price
    
    # Create sale with the client_id from found/created client
    db_sale = Sale(
        client_id=client.id,
        product_name=sale.product_name,
        quantity=sale.quantity,
        unit_price=sale.unit_price,
        is_credit=sale.is_credit,
        total_amount=total_amount,
        date_time=sale.date_time if sale.date_time else datetime.utcnow()
    )
    
    db.add(db_sale)
    
    # Update inventory
    inventory_item.stock_quantity -= sale.quantity
    
    # Handle payment based on amount_paid and sale type
    amount_paid = sale.amount_paid or Decimal('0.00')
    
    # Determine payment approach
    if not sale.is_credit and amount_paid == 0:
        # Traditional cash sale - full payment
        amount_paid = total_amount
    
    if amount_paid > 0:
        # Create payment record for any amount paid
        payment = Payment(
            client_id=client.id,
            sale_id=None,  # Will be set after sale is committed
            amount_paid=amount_paid,
            date_time=sale.date_time if sale.date_time else datetime.utcnow(),
            notes=f"{'Cash payment' if not sale.is_credit else 'Partial payment'} at time of sale"
        )
        db.add(payment)
        
        # Commit to get the sale ID
        db.commit()
        db.refresh(db_sale)
        
        # Update payment with sale ID
        payment.sale_id = db_sale.id
        
        # Update payment status based on amount paid
        db_sale.is_fully_paid = amount_paid >= total_amount
        db.commit()
        db.refresh(payment)
    else:
        # No payment made - pure credit sale
        db_sale.is_fully_paid = False
        db.commit()
        db.refresh(db_sale)
    
    return db_sale

def get_sales(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Sale).offset(skip).limit(limit).all()

def get_sale(db: Session, sale_id: int):
    return db.query(Sale).filter(Sale.id == sale_id).first()

# Payment CRUD operations
def create_payment(db: Session, payment: PaymentCreate):
    # Create payment with optional date_time override
    payment_data = payment.dict(exclude={'date_time'})
    db_payment = Payment(
        **payment_data,
        date_time=payment.date_time if payment.date_time else datetime.utcnow()
    )
    db.add(db_payment)
    
    # Update sale payment status if payment is linked to a sale
    if payment.sale_id:
        update_sale_payment_status(db, payment.sale_id)
    
    db.commit()
    db.refresh(db_payment)
    return db_payment

def update_sale_payment_status(db: Session, sale_id: int):
    """Update the is_fully_paid status for a sale based on payments"""
    sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not sale:
        return
    
    # Calculate total payments for this sale
    payments = db.query(Payment).filter(Payment.sale_id == sale_id).all()
    total_paid = sum(payment.amount_paid for payment in payments)
    
    # Update payment status
    sale.is_fully_paid = total_paid >= sale.total_amount
    
    return sale

def get_sale_payment_details(db: Session, sale: Sale):
    """Calculate payment details for a sale"""
    # Get total payments for this sale
    total_payments = db.query(func.sum(Payment.amount_paid)).filter(
        Payment.sale_id == sale.id
    ).scalar() or Decimal('0.00')
    
    # Get payment count
    payment_count = db.query(func.count(Payment.id)).filter(
        Payment.sale_id == sale.id
    ).scalar() or 0
    
    # Calculate balance due
    balance_due = sale.total_amount - total_payments
    
    return {
        'amount_paid': total_payments,
        'balance_due': max(balance_due, Decimal('0.00')),  # Ensure non-negative
        'payment_count': payment_count,
        'is_fully_paid': total_payments >= sale.total_amount
    }

def get_payments(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Payment).offset(skip).limit(limit).all()

# Inventory CRUD operations
def get_inventory(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Inventory).offset(skip).limit(limit).all()

def create_inventory_item(db: Session, item: InventoryCreate):
    db_item = Inventory(**item.dict())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def update_inventory_item(db: Session, item_id: int, item: InventoryUpdate):
    db_item = db.query(Inventory).filter(Inventory.id == item_id).first()
    if db_item:
        update_data = item.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_item, field, value)
        db.commit()
        db.refresh(db_item)
    return db_item

def delete_inventory_item(db: Session, item_id: int):
    db_item = db.query(Inventory).filter(Inventory.id == item_id).first()
    if db_item:
        db.delete(db_item)
        db.commit()
        return True
    return False

# Report functions
def get_outstanding_balances(db: Session) -> List[OutstandingBalance]:
    """Get outstanding balances for all clients with credit sales"""
    balances = []
    
    # Get all clients
    clients = db.query(Client).all()
    
    for client in clients:
        # Get total credit sales for this client
        credit_sales_total = db.query(func.coalesce(func.sum(Sale.total_amount), 0))\
                            .filter(Sale.client_id == client.id, Sale.is_credit == True)\
                            .scalar()
        
        if credit_sales_total == 0:
            continue  # Skip clients with no credit sales
        
        # Get ALL payments for this client (both specific sale payments and general payments)
        # We count all payments because they reduce the client's overall debt
        total_payments = db.query(func.coalesce(func.sum(Payment.amount_paid), 0))\
                        .filter(Payment.client_id == client.id)\
                        .scalar()
        
        # Calculate outstanding balance
        outstanding = credit_sales_total - total_payments
        
        if outstanding > 0:  # Only include clients with outstanding balances
            balances.append(OutstandingBalance(
                client_id=client.id,
                client_name=client.name,
                phone=client.phone,
                total_sales=credit_sales_total,  # Only credit sales
                total_payments=total_payments,  # All payments for this client
                outstanding_balance=outstanding
            ))
    
    return balances

def get_sales_summary(db: Session, start_date: Optional[date] = None, end_date: Optional[date] = None) -> SalesSummary:
    """Get sales summary for a given period"""
    query = db.query(Sale)
    
    if start_date:
        query = query.filter(func.date(Sale.date_time) >= start_date)
    if end_date:
        query = query.filter(func.date(Sale.date_time) <= end_date)
    
    sales = query.all()
    
    total_sales = sum(sale.total_amount for sale in sales)
    total_credit_sales = sum(sale.total_amount for sale in sales if sale.is_credit)
    total_cash_sales = total_sales - total_credit_sales
    
    period = "All time"
    if start_date and end_date:
        period = f"{start_date} to {end_date}"
    elif start_date:
        period = f"From {start_date}"
    elif end_date:
        period = f"Until {end_date}"
    
    return SalesSummary(
        period=period,
        total_sales=total_sales,
        total_credit_sales=total_credit_sales,
        total_cash_sales=total_cash_sales,
        number_of_transactions=len(sales)
    )

def get_top_customers(db: Session, limit: int = 5) -> List[TopCustomer]:
    """Get top customers by total purchases"""
    results = db.query(
        Client.id,
        Client.name,
        Client.phone,
        func.sum(Sale.total_amount).label('total_purchases'),
        func.count(Sale.id).label('number_of_purchases')
    ).join(Sale, Sale.client_id == Client.id)\
     .group_by(Client.id, Client.name, Client.phone)\
     .order_by(func.sum(Sale.total_amount).desc())\
     .limit(limit)\
     .all()
    
    return [TopCustomer(
        client_id=result.id,
        client_name=result.name,
        phone=result.phone,
        total_purchases=result.total_purchases,
        number_of_purchases=result.number_of_purchases
    ) for result in results]

# Invoice generation (returning HTML for now, can be converted to PDF later)
def generate_invoice_pdf(db: Session, sale_id: int) -> Optional[str]:
    """Generate HTML invoice for a sale (PDF generation temporarily disabled)"""
    sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not sale:
        return None
    
    client = db.query(Client).filter(Client.id == sale.client_id).first()
    
    # Calculate payments for this sale
    payments = db.query(Payment).filter(Payment.sale_id == sale_id).all()
    total_paid = sum(payment.amount_paid for payment in payments)
    outstanding = sale.total_amount - total_paid
    
    # Load template
    env = Environment(loader=FileSystemLoader('templates'))
    template = env.get_template('invoice.html')
    
    # Render HTML
    html_content = template.render(
        sale=sale,
        client=client,
        payments=payments,
        total_paid=total_paid,
        outstanding=outstanding,
        business_name="Emjack Mart",
        business_phone="+233546931254",
        business_email="emjackmart@gmail.com"
    )
    
    # Create client-friendly filename
    client_name_clean = "".join(c for c in client.name if c.isalnum() or c in (' ', '-', '_')).rstrip()
    client_name_clean = client_name_clean.replace(' ', '_')
    
    # Save HTML file temporarily (can be converted to PDF manually)
    temp_dir = tempfile.gettempdir()
    html_path = os.path.join(temp_dir, f"Invoice_{client_name_clean}_{sale.invoice_number}.html")
    
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return html_path

def generate_invoice_pdf_format(db: Session, sale_id: int) -> Optional[str]:
    """Generate PDF invoice for a sale"""
    import pdfkit
    
    sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not sale:
        return None
    
    client = db.query(Client).filter(Client.id == sale.client_id).first()
    
    # Calculate payments for this sale
    payments = db.query(Payment).filter(Payment.sale_id == sale_id).all()
    total_paid = sum(payment.amount_paid for payment in payments)
    outstanding = sale.total_amount - total_paid
    
    # Load template
    env = Environment(loader=FileSystemLoader('templates'))
    template = env.get_template('invoice.html')
    
    # Render HTML
    html_content = template.render(
        sale=sale,
        client=client,
        payments=payments,
        total_paid=total_paid,
        outstanding=outstanding,
        business_name="Emjack Mart",
        business_phone="+233546931254",
        business_email="emjackmart@gmail.com"
    )
    
    # Create client-friendly filename
    client_name_clean = "".join(c for c in client.name if c.isalnum() or c in (' ', '-', '_')).rstrip()
    client_name_clean = client_name_clean.replace(' ', '_')
    
    try:
        # Save PDF file
        temp_dir = tempfile.gettempdir()
        pdf_path = os.path.join(temp_dir, f"Invoice_{client_name_clean}_{sale.invoice_number}.pdf")
        
        # Configure pdfkit options
        options = {
            'page-size': 'A4',
            'margin-top': '0.75in',
            'margin-right': '0.75in',
            'margin-bottom': '0.75in',
            'margin-left': '0.75in',
            'encoding': 'UTF-8',
            'no-outline': None
        }
        
        pdfkit.from_string(html_content, pdf_path, options=options)
        return pdf_path
        
    except Exception as e:
        print(f"PDF generation error: {e}")
        # Fall back to HTML if PDF generation fails
        html_path = os.path.join(temp_dir, f"Invoice_{client_name_clean}_{sale.invoice_number}.html")
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        return html_path

def generate_invoice_jpg_format(db: Session, sale_id: int) -> Optional[str]:
    """Generate JPG invoice for a sale"""
    from html2image import Html2Image
    
    sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not sale:
        return None
    
    client = db.query(Client).filter(Client.id == sale.client_id).first()
    
    # Calculate payments for this sale
    payments = db.query(Payment).filter(Payment.sale_id == sale_id).all()
    total_paid = sum(payment.amount_paid for payment in payments)
    outstanding = sale.total_amount - total_paid
    
    # Load template
    env = Environment(loader=FileSystemLoader('templates'))
    template = env.get_template('invoice.html')
    
    # Render HTML
    html_content = template.render(
        sale=sale,
        client=client,
        payments=payments,
        total_paid=total_paid,
        outstanding=outstanding,
        business_name="Emjack Mart",
        business_phone="+233546931254",
        business_email="emjackmart@gmail.com"
    )
    
    # Create client-friendly filename
    client_name_clean = "".join(c for c in client.name if c.isalnum() or c in (' ', '-', '_')).rstrip()
    client_name_clean = client_name_clean.replace(' ', '_')
    
    try:
        # Save JPG file
        temp_dir = tempfile.gettempdir()
        filename = f"Invoice_{client_name_clean}_{sale.invoice_number}"
        
        hti = Html2Image(output_path=temp_dir)
        hti.screenshot(html_str=html_content, save_as=f"{filename}.jpg", size=(800, 1000))
        
        jpg_path = os.path.join(temp_dir, f"{filename}.jpg")
        return jpg_path if os.path.exists(jpg_path) else None
        
    except Exception as e:
        print(f"JPG generation error: {e}")
        return None

def generate_payment_receipt(db: Session, payment_id: int) -> Optional[str]:
    """Generate HTML payment receipt for a payment"""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        return None
    
    # Get client information
    client = db.query(Client).filter(Client.id == payment.client_id).first()
    if not client:
        return None
    
    # Get business information from config
    from config import BUSINESS_NAME, BUSINESS_ADDRESS, BUSINESS_PHONE, BUSINESS_EMAIL
    
    # Generate receipt number
    receipt_number = f"REC-{payment.id:06d}-{payment.date_time.strftime('%Y%m%d')}"
    
    # Get related sale information if available
    sale_info = ""
    total_cost = 0
    payment_type_info = ""
    
    if payment.sale_id:
        sale = db.query(Sale).filter(Sale.id == payment.sale_id).first()
        if sale:
            total_cost = float(sale.total_amount)
            # Check if this is a credit sale (has invoice)
            if sale.is_credit:
                payment_type_info = f"""
                <tr style="background-color: #e3f2fd;">
                    <td colspan="2" style="text-align: center; font-weight: bold; color: #1976d2; padding: 15px;">
                        💳 CREDIT SALE PAYMENT
                    </td>
                </tr>
                """
                sale_info = f"""
                <tr>
                    <td><strong>Invoice Number:</strong></td>
                    <td style="color: #1976d2; font-weight: bold;">{sale.invoice_number}</td>
                </tr>
                <tr>
                    <td><strong>Product:</strong></td>
                    <td>{sale.product_name} (Qty: {sale.quantity})</td>
                </tr>
                <tr>
                    <td><strong>Total Sale Amount:</strong></td>
                    <td><strong>¢{total_cost:,.2f}</strong></td>
                </tr>
                <tr>
                    <td><strong>Invoice Date:</strong></td>
                    <td>{sale.date_time.strftime('%Y-%m-%d %H:%M')}</td>
                </tr>
                """
            else:
                # Cash sale
                payment_type_info = f"""
                <tr style="background-color: #e8f5e8;">
                    <td colspan="2" style="text-align: center; font-weight: bold; color: #2e7d32; padding: 15px;">
                        💵 CASH SALE PAYMENT
                    </td>
                </tr>
                """
                sale_info = f"""
                <tr>
                    <td><strong>Sale Reference:</strong></td>
                    <td>{sale.invoice_number}</td>
                </tr>
                <tr>
                    <td><strong>Product:</strong></td>
                    <td>{sale.product_name} (Qty: {sale.quantity})</td>
                </tr>
                <tr>
                    <td><strong>Total Sale Amount:</strong></td>
                    <td><strong>¢{total_cost:,.2f}</strong></td>
                </tr>
                """
    else:
        # General payment not linked to specific sale
        payment_type_info = f"""
        <tr style="background-color: #fff3e0;">
            <td colspan="2" style="text-align: center; font-weight: bold; color: #f57c00; padding: 15px;">
                🏦 GENERAL ACCOUNT PAYMENT
            </td>
        </tr>
        """
    
    # Calculate the outstanding balance BEFORE this payment
    # If payment is linked to a specific sale, calculate balance for that sale
    if payment.sale_id:
        sale = db.query(Sale).filter(Sale.id == payment.sale_id).first()
        if sale:
            # Get all payments for this specific sale (excluding current payment)
            sale_payments = db.query(func.sum(Payment.amount_paid)).filter(
                Payment.sale_id == payment.sale_id,
                Payment.id != payment.id
            ).scalar() or 0
            
            # Balance before this payment for the specific sale
            balance_before_payment = float(sale.total_amount) - float(sale_payments)
            
            # Outstanding balance after this payment
            current_balance = balance_before_payment - float(payment.amount_paid)
        else:
            balance_before_payment = 0
            current_balance = 0
    else:
        # For general payments not linked to specific sales, use client-wide calculation
        credit_sales = db.query(Sale).filter(
            Sale.client_id == client.id,
            Sale.is_credit == True
        ).all()
        
        # Calculate total credit amount
        total_credit = sum(float(sale.total_amount) for sale in credit_sales)
        
        # Get all payments for this client (excluding current payment)
        total_payments = db.query(func.sum(Payment.amount_paid)).filter(
            Payment.client_id == client.id,
            Payment.id != payment.id
        ).scalar() or 0
        
        # Outstanding balance before this payment
        balance_before_payment = total_credit - float(total_payments)
        
        # Outstanding balance after this payment
        current_balance = balance_before_payment - float(payment.amount_paid)
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Payment Receipt - {receipt_number}</title>
        <style>
            body {{
                font-family: 'Segoe UI', Arial, sans-serif;
                margin: 0;
                padding: 20px;
                background-color: #f8f9fa;
            }}
            .receipt {{
                max-width: 600px;
                margin: 0 auto;
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 0 20px rgba(0,0,0,0.1);
            }}
            .header {{
                text-align: center;
                margin-bottom: 30px;
                padding-bottom: 20px;
                border-bottom: 2px solid #007bff;
            }}
            .business-name {{
                font-size: 28px;
                font-weight: bold;
                color: #007bff;
                margin-bottom: 5px;
            }}
            .business-info {{
                color: #666;
                font-size: 14px;
            }}
            .receipt-title {{
                background: #007bff;
                color: white;
                padding: 15px;
                margin: 20px -30px;
                text-align: center;
                font-size: 20px;
                font-weight: bold;
            }}
            .receipt-number {{
                text-align: center;
                font-size: 18px;
                margin: 20px 0;
                color: #007bff;
                font-weight: bold;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 20px 0;
            }}
            td {{
                padding: 12px 8px;
                border-bottom: 1px solid #eee;
                vertical-align: top;
            }}
            td:first-child {{
                font-weight: bold;
                color: #333;
                width: 40%;
            }}
            .amount {{
                font-size: 24px;
                font-weight: bold;
                color: #28a745;
                text-align: center;
                background: #f8f9fa;
                padding: 20px;
                border-radius: 8px;
                margin: 20px 0;
            }}
            .balance-section {{
                background: #fff3cd;
                padding: 15px;
                border-radius: 8px;
                margin: 20px 0;
                border-left: 4px solid #ffc107;
            }}
            .footer {{
                text-align: center;
                margin-top: 30px;
                padding-top: 20px;
                border-top: 1px solid #eee;
                color: #666;
                font-size: 12px;
            }}
            .thank-you {{
                text-align: center;
                font-size: 18px;
                color: #007bff;
                margin: 20px 0;
                font-weight: bold;
            }}
            .print-btn {{
                text-align: center;
                margin: 20px 0;
            }}
            .print-btn button {{
                background: #007bff;
                color: white;
                border: none;
                padding: 12px 30px;
                border-radius: 5px;
                font-size: 16px;
                cursor: pointer;
            }}
            @media print {{
                body {{ margin: 0; padding: 0; background: white; }}
                .receipt {{ box-shadow: none; margin: 0; }}
                .print-btn {{ display: none; }}
            }}
        </style>
    </head>
    <body>
        <div class="receipt">
            <div class="header">
                <div class="business-name">{BUSINESS_NAME}</div>
                <div class="business-info">
                    {BUSINESS_ADDRESS}<br>
                    Tel: {BUSINESS_PHONE} | Email: {BUSINESS_EMAIL}
                </div>
            </div>
            
            <div class="receipt-title">PAYMENT RECEIPT</div>
            
            <div class="receipt-number">Receipt #: {receipt_number}</div>
            
            <table>
                {payment_type_info}
                <tr>
                    <td><strong>Date & Time:</strong></td>
                    <td>{payment.date_time.strftime('%Y-%m-%d %H:%M:%S')}</td>
                </tr>
                <tr>
                    <td><strong>Client Name:</strong></td>
                    <td>{client.name}</td>
                </tr>
                <tr>
                    <td><strong>Phone:</strong></td>
                    <td>{client.phone}</td>
                </tr>
                <tr>
                    <td><strong>Address:</strong></td>
                    <td>{client.address or 'N/A'}</td>
                </tr>
                {sale_info}
                <tr>
                    <td><strong>Payment Notes:</strong></td>
                    <td>{payment.notes or 'No additional notes'}</td>
                </tr>
            </table>
            
            <div class="amount">
                AMOUNT PAID: ¢{payment.amount_paid:,.2f}
            </div>
            
            <div class="balance-section">
                <strong>Account Balance Information:</strong><br>
                Balance Before Payment: <strong>¢{balance_before_payment:,.2f}</strong><br>
                Amount Paid: <strong>¢{payment.amount_paid:,.2f}</strong><br>
                Remaining Outstanding Balance: <strong>¢{current_balance:,.2f}</strong>
            </div>
            
            <div class="thank-you">
                Thank you for your payment!
            </div>
            
            <div class="print-btn">
                <button onclick="window.print()">🖨️ Print Receipt</button>
            </div>
            
            {f'''
            <div style="text-align: center; margin: 20px 0; padding: 15px; background: #f8f9fa; border-radius: 8px;">
                <p style="margin: 0 0 10px 0; color: #666;">Related Documents:</p>
                <a href="http://localhost:8001/api/invoices/{payment.sale_id}" target="_blank" style="display: inline-block; background: #007bff; color: white; padding: 8px 16px; text-decoration: none; border-radius: 4px; margin: 0 5px;">
                    📄 View Invoice
                </a>
                <a href="http://localhost:8001/api/invoices/{payment.sale_id}/pdf" target="_blank" style="display: inline-block; background: #dc3545; color: white; padding: 8px 16px; text-decoration: none; border-radius: 4px; margin: 0 5px;">
                    📑 Download PDF
                </a>
            </div>
            ''' if payment.sale_id and total_cost > 0 else ''}
            
            <div class="footer">
                This is a computer-generated receipt.<br>
                Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </div>
        </div>
    </body>
    </html>
    """
    
    # Save to temporary file
    try:
        import tempfile
        temp_dir = tempfile.gettempdir()
        
        # Create client-friendly filename
        client_name_clean = "".join(c for c in client.name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        client_name_clean = client_name_clean.replace(' ', '_')
        
        filename = f"Receipt_{client_name_clean}_{receipt_number}.html"
        file_path = os.path.join(temp_dir, filename)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return file_path
        
    except Exception as e:
        print(f"Receipt generation error: {e}")
        return None

# Enhanced Time-Based Analytics Functions

def get_daily_sales_summary(db: Session, days: int = 7) -> List[dict]:
    """Get daily sales summary for the last N days"""
    from datetime import datetime, timedelta
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days-1)
    
    # Query sales grouped by date
    results = db.query(
        func.date(Sale.date_time).label('sale_date'),
        func.sum(Sale.total_amount).label('total_sales'),
        func.sum(func.case([(Sale.is_credit == True, Sale.total_amount)], else_=0)).label('credit_sales'),
        func.count(Sale.id).label('transaction_count')
    ).filter(
        func.date(Sale.date_time) >= start_date,
        func.date(Sale.date_time) <= end_date
    ).group_by(func.date(Sale.date_time)).order_by(func.date(Sale.date_time)).all()
    
    return [{
        'date': result.sale_date.strftime('%Y-%m-%d'),
        'total_sales': float(result.total_sales or 0),
        'credit_sales': float(result.credit_sales or 0),
        'cash_sales': float((result.total_sales or 0) - (result.credit_sales or 0)),
        'transaction_count': result.transaction_count
    } for result in results]

def get_hourly_sales_pattern(db: Session, date_filter: Optional[date] = None) -> List[dict]:
    """Get sales pattern by hour of day"""
    query = db.query(
        func.extract('hour', Sale.date_time).label('hour'),
        func.sum(Sale.total_amount).label('total_sales'),
        func.count(Sale.id).label('transaction_count')
    )
    
    if date_filter:
        query = query.filter(func.date(Sale.date_time) == date_filter)
    
    results = query.group_by(func.extract('hour', Sale.date_time)).order_by(func.extract('hour', Sale.date_time)).all()
    
    return [{
        'hour': int(result.hour),
        'hour_display': f"{int(result.hour):02d}:00",
        'total_sales': float(result.total_sales or 0),
        'transaction_count': result.transaction_count
    } for result in results]

def get_weekly_payment_summary(db: Session, weeks: int = 4) -> List[dict]:
    """Get weekly payment summary for the last N weeks"""
    from datetime import datetime, timedelta
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(weeks=weeks)
    
    # Query payments grouped by week
    results = db.query(
        func.extract('week', Payment.date_time).label('week_number'),
        func.extract('year', Payment.date_time).label('year'),
        func.sum(Payment.amount_paid).label('total_payments'),
        func.count(Payment.id).label('payment_count'),
        func.count(func.distinct(Payment.client_id)).label('unique_clients')
    ).filter(
        Payment.date_time >= start_date
    ).group_by(
        func.extract('week', Payment.date_time),
        func.extract('year', Payment.date_time)
    ).order_by(
        func.extract('year', Payment.date_time),
        func.extract('week', Payment.date_time)
    ).all()
    
    return [{
        'week': f"{int(result.year)}-W{int(result.week_number):02d}",
        'total_payments': float(result.total_payments or 0),
        'payment_count': result.payment_count,
        'unique_clients': result.unique_clients
    } for result in results]

def get_monthly_trends(db: Session, months: int = 6) -> dict:
    """Get monthly trends for sales and payments"""
    from datetime import datetime, timedelta
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=months*30)  # Approximate
    
    # Sales by month
    sales_results = db.query(
        func.extract('year', Sale.date_time).label('year'),
        func.extract('month', Sale.date_time).label('month'),
        func.sum(Sale.total_amount).label('total_sales'),
        func.count(Sale.id).label('sales_count'),
        func.sum(func.case([(Sale.is_credit == True, Sale.total_amount)], else_=0)).label('credit_sales')
    ).filter(
        Sale.date_time >= start_date
    ).group_by(
        func.extract('year', Sale.date_time),
        func.extract('month', Sale.date_time)
    ).order_by(
        func.extract('year', Sale.date_time),
        func.extract('month', Sale.date_time)
    ).all()
    
    # Payments by month
    payment_results = db.query(
        func.extract('year', Payment.date_time).label('year'),
        func.extract('month', Payment.date_time).label('month'),
        func.sum(Payment.amount_paid).label('total_payments'),
        func.count(Payment.id).label('payment_count')
    ).filter(
        Payment.date_time >= start_date
    ).group_by(
        func.extract('year', Payment.date_time),
        func.extract('month', Payment.date_time)
    ).order_by(
        func.extract('year', Payment.date_time),
        func.extract('month', Payment.date_time)
    ).all()
    
    sales_data = [{
        'month': f"{int(result.year)}-{int(result.month):02d}",
        'total_sales': float(result.total_sales or 0),
        'credit_sales': float(result.credit_sales or 0),
        'cash_sales': float((result.total_sales or 0) - (result.credit_sales or 0)),
        'sales_count': result.sales_count
    } for result in sales_results]
    
    payment_data = [{
        'month': f"{int(result.year)}-{int(result.month):02d}",
        'total_payments': float(result.total_payments or 0),
        'payment_count': result.payment_count
    } for result in payment_results]
    
    return {
        'sales': sales_data,
        'payments': payment_data
    }

def get_client_payment_timeline(db: Session, client_id: int) -> dict:
    """Get complete transaction timeline for a specific client"""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        return None
    
    # Get all sales for this client
    sales = db.query(Sale).filter(Sale.client_id == client_id).order_by(Sale.date_time.desc()).all()
    
    # Get all payments for this client
    payments = db.query(Payment).filter(Payment.client_id == client_id).order_by(Payment.date_time.desc()).all()
    
    # Create timeline combining sales and payments
    timeline = []
    
    for sale in sales:
        timeline.append({
            'type': 'sale',
            'date_time': sale.date_time.isoformat(),
            'amount': float(sale.total_amount),
            'details': {
                'invoice_number': sale.invoice_number,
                'product_name': sale.product_name,
                'quantity': sale.quantity,
                'unit_price': float(sale.unit_price),
                'is_credit': sale.is_credit
            }
        })
    
    for payment in payments:
        timeline.append({
            'type': 'payment',
            'date_time': payment.date_time.isoformat(),
            'amount': float(payment.amount_paid),
            'details': {
                'sale_id': payment.sale_id,
                'notes': payment.notes
            }
        })
    
    # Sort by date_time descending
    timeline.sort(key=lambda x: x['date_time'], reverse=True)
    
    # Calculate totals
    total_sales = sum(sale.total_amount for sale in sales)
    total_payments = sum(payment.amount_paid for payment in payments)
    outstanding_balance = total_sales - total_payments
    
    return {
        'client': {
            'id': client.id,
            'name': client.name,
            'phone': client.phone,
            'address': client.address
        },
        'summary': {
            'total_sales': float(total_sales),
            'total_payments': float(total_payments),
            'outstanding_balance': float(outstanding_balance),
            'number_of_sales': len(sales),
            'number_of_payments': len(payments)
        },
        'timeline': timeline
    }
def get_daily_sales_summary(db: Session, days: int = 7):
    """Get sales summary for each day in the last N days"""
    from datetime import timedelta
    
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=days-1)
    
    # Get sales grouped by date
    daily_sales = db.query(
        func.date(Sale.date_time).label('sale_date'),
        func.sum(Sale.total_amount).label('total_sales'),
        func.sum(func.case([(Sale.is_credit == True, Sale.total_amount)], else_=0)).label('credit_sales'),
        func.count(Sale.id).label('transaction_count')
    ).filter(
        func.date(Sale.date_time) >= start_date,
        func.date(Sale.date_time) <= end_date
    ).group_by(func.date(Sale.date_time)).order_by(func.date(Sale.date_time)).all()
    
    return daily_sales

def get_hourly_sales_pattern(db: Session, date_filter: Optional[date] = None):
    """Get sales pattern by hour of day for better staffing decisions"""
    query = db.query(
        func.extract('hour', Sale.date_time).label('hour'),
        func.sum(Sale.total_amount).label('total_sales'),
        func.count(Sale.id).label('transaction_count')
    )
    
    if date_filter:
        query = query.filter(func.date(Sale.date_time) == date_filter)
    
    return query.group_by(func.extract('hour', Sale.date_time)).order_by(func.extract('hour', Sale.date_time)).all()

def get_weekly_payment_summary(db: Session, weeks: int = 4):
    """Get payment summary for each week in the last N weeks"""
    from datetime import timedelta
    
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(weeks=weeks*7)
    
    # Get payments grouped by week
    weekly_payments = db.query(
        func.date_trunc('week', Payment.date_time).label('week_start'),
        func.sum(Payment.amount_paid).label('total_payments'),
        func.count(Payment.id).label('payment_count'),
        func.count(func.distinct(Payment.client_id)).label('unique_clients')
    ).filter(
        func.date(Payment.date_time) >= start_date,
        func.date(Payment.date_time) <= end_date
    ).group_by(func.date_trunc('week', Payment.date_time)).order_by(func.date_trunc('week', Payment.date_time)).all()
    
    return weekly_payments

def get_monthly_trends(db: Session, months: int = 6):
    """Get monthly sales and payment trends"""
    from datetime import timedelta
    
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=months*30)
    
    # Monthly sales
    monthly_sales = db.query(
        func.date_trunc('month', Sale.date_time).label('month'),
        func.sum(Sale.total_amount).label('total_sales'),
        func.count(Sale.id).label('transaction_count')
    ).filter(
        func.date(Sale.date_time) >= start_date
    ).group_by(func.date_trunc('month', Sale.date_time)).order_by(func.date_trunc('month', Sale.date_time)).all()
    
    # Monthly payments
    monthly_payments = db.query(
        func.date_trunc('month', Payment.date_time).label('month'),
        func.sum(Payment.amount_paid).label('total_payments'),
        func.count(Payment.id).label('payment_count')
    ).filter(
        func.date(Payment.date_time) >= start_date
    ).group_by(func.date_trunc('month', Payment.date_time)).order_by(func.date_trunc('month', Payment.date_time)).all()
    
    return {
        'sales': monthly_sales,
        'payments': monthly_payments
    }

def get_client_payment_timeline(db: Session, client_id: int):
    """Get detailed payment timeline for a specific client"""
    client_payments = db.query(Payment).filter(
        Payment.client_id == client_id
    ).order_by(Payment.date_time.desc()).all()
    
    client_sales = db.query(Sale).filter(
        Sale.client_id == client_id
    ).order_by(Sale.date_time.desc()).all()
    
    return {
        'payments': client_payments,
        'sales': client_sales
    }