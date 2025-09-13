from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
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
        # Create new client with just the name (phone will be empty for now)
        client = Client(
            name=sale.client_name,
            phone="",  # Empty phone - can be updated later in clients section
            address=""
        )
        db.add(client)
        db.flush()  # Get the client ID without committing yet
    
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
    results = db.query(
        Client.id,
        Client.name,
        Client.phone,
        func.coalesce(func.sum(Sale.total_amount), 0).label('total_sales'),
        func.coalesce(func.sum(Payment.amount_paid), 0).label('total_payments')
    ).outerjoin(Sale, and_(Sale.client_id == Client.id, Sale.is_credit == True))\
     .outerjoin(Payment, and_(Payment.client_id == Client.id, Payment.sale_id == Sale.id))\
     .group_by(Client.id, Client.name, Client.phone)\
     .all()
    
    balances = []
    for result in results:
        outstanding = result.total_sales - result.total_payments
        if outstanding > 0:  # Only include clients with outstanding balances
            balances.append(OutstandingBalance(
                client_id=result.id,
                client_name=result.name,
                phone=result.phone,
                total_sales=result.total_sales,
                total_payments=result.total_payments,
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
    
    # Save HTML file temporarily (can be converted to PDF manually)
    temp_dir = tempfile.gettempdir()
    html_path = os.path.join(temp_dir, f"invoice_{sale_id}.html")
    
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return html_path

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