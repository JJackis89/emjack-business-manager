from fastapi import FastAPI, Request, Depends, HTTPException, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date
import uvicorn

from database import SessionLocal, engine
from models import Base, Client, Sale, Payment, Inventory
from schemas import (
    ClientCreate, ClientResponse, ClientUpdate,
    SaleCreate, SaleResponse, SaleWithPayments,
    PaymentCreate, PaymentResponse,
    InventoryCreate, InventoryResponse, InventoryUpdate
)
from services import (
    create_client, get_clients, get_client, update_client, delete_client,
    create_sale, get_sales, get_sale,
    create_payment, get_payments, get_sale_payment_details,
    get_inventory, create_inventory_item, update_inventory_item, delete_inventory_item,
    get_outstanding_balances, get_sales_summary, get_top_customers,
    generate_invoice_pdf
)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Emjack Mart API", description="Emjack Mart Business Management System", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
async def root(request: Request, db: Session = Depends(get_db)):
    # Get dashboard data using available functions
    clients = get_clients(db, limit=1000)  # Get all clients to count
    sales = get_sales(db, limit=1000)      # Get all sales to count
    inventory = get_inventory(db, limit=1000)  # Get all inventory
    
    total_clients = len(clients)
    total_sales = len(sales)
    total_revenue = sum(sale.total_amount for sale in sales)
    
    # Get outstanding balances and recent sales
    pending_payments = get_outstanding_balances(db)
    recent_sales = get_sales(db, limit=5)
    
    # Count low stock items (less than 10)
    low_stock_items = [item for item in inventory if item.stock_quantity < 10]
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "total_clients": total_clients,
        "total_sales": total_sales,
        "total_revenue": total_revenue,
        "pending_payments": pending_payments,
        "low_stock_items": low_stock_items,
        "recent_sales": recent_sales
    })

# API Routes

# Client endpoints
@app.post("/api/clients", response_model=ClientResponse)
def create_client_endpoint(client: ClientCreate, db: Session = Depends(get_db)):
    return create_client(db, client)

@app.get("/api/clients", response_model=List[ClientResponse])
def get_clients_endpoint(db: Session = Depends(get_db)):
    return get_clients(db)

@app.get("/api/clients/{client_id}", response_model=ClientResponse)
def get_client_endpoint(client_id: int, db: Session = Depends(get_db)):
    client = get_client(db, client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return client

@app.put("/api/clients/{client_id}", response_model=ClientResponse)
def update_client_endpoint(client_id: int, client: ClientUpdate, db: Session = Depends(get_db)):
    updated_client = update_client(db, client_id, client)
    if not updated_client:
        raise HTTPException(status_code=404, detail="Client not found")
    return updated_client

@app.delete("/api/clients/{client_id}")
def delete_client_endpoint(client_id: int, db: Session = Depends(get_db)):
    try:
        success = delete_client(db, client_id)
        if not success:
            raise HTTPException(status_code=404, detail="Client not found")
        return {"message": "Client deleted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# Sale endpoints
@app.post("/api/sales", response_model=SaleResponse)
def create_sale_endpoint(sale: SaleCreate, db: Session = Depends(get_db)):
    try:
        return create_sale(db, sale)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/sales", response_model=List[SaleResponse])
def get_sales_endpoint(db: Session = Depends(get_db)):
    sales = get_sales(db)
    # Add payment details to each sale
    sales_with_details = []
    for sale in sales:
        payment_details = get_sale_payment_details(db, sale)
        sale_dict = sale.__dict__.copy()
        sale_dict.update(payment_details)
        sales_with_details.append(SaleResponse(**sale_dict))
    return sales_with_details

@app.get("/api/sales/{sale_id}", response_model=SaleWithPayments)
def get_sale_endpoint(sale_id: int, db: Session = Depends(get_db)):
    sale = get_sale(db, sale_id)
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")
    
    # Get payment details
    payment_details = get_sale_payment_details(db, sale)
    sale_dict = sale.__dict__.copy()
    sale_dict.update(payment_details)
    
    # Get all payments for this sale
    payments = db.query(Payment).filter(Payment.sale_id == sale_id).all()
    
    return SaleWithPayments(**sale_dict, payments=payments)

# Payment endpoints
@app.post("/api/payments", response_model=PaymentResponse)
def create_payment_endpoint(payment: PaymentCreate, db: Session = Depends(get_db)):
    return create_payment(db, payment)

@app.get("/api/payments", response_model=List[PaymentResponse])
def get_payments_endpoint(db: Session = Depends(get_db)):
    return get_payments(db)

# Inventory endpoints
@app.get("/api/inventory", response_model=List[InventoryResponse])
def get_inventory_endpoint(db: Session = Depends(get_db)):
    return get_inventory(db)

@app.post("/api/inventory", response_model=InventoryResponse)
def create_inventory_endpoint(item: InventoryCreate, db: Session = Depends(get_db)):
    return create_inventory_item(db, item)

@app.put("/api/inventory/{item_id}", response_model=InventoryResponse)
def update_inventory_endpoint(item_id: int, item: InventoryUpdate, db: Session = Depends(get_db)):
    updated_item = update_inventory_item(db, item_id, item)
    if not updated_item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    return updated_item

@app.delete("/api/inventory/{item_id}")
def delete_inventory_endpoint(item_id: int, db: Session = Depends(get_db)):
    success = delete_inventory_item(db, item_id)
    if not success:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    return {"message": "Inventory item deleted successfully"}

# Report endpoints
@app.get("/api/reports/outstanding-balances")
def get_outstanding_balances_endpoint(db: Session = Depends(get_db)):
    return get_outstanding_balances(db)

@app.get("/api/reports/sales-summary")
def get_sales_summary_endpoint(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    return get_sales_summary(db, start_date, end_date)

@app.get("/api/reports/top-customers")
def get_top_customers_endpoint(limit: int = 5, db: Session = Depends(get_db)):
    return get_top_customers(db, limit)

# Invoice endpoint
@app.get("/api/invoices/{sale_id}")
def generate_invoice_endpoint(sale_id: int, db: Session = Depends(get_db)):
    html_path = generate_invoice_pdf(db, sale_id)
    if not html_path:
        raise HTTPException(status_code=404, detail="Sale not found")
    return FileResponse(html_path, media_type="text/html", filename=f"invoice_{sale_id}.html")

# Enhanced Time-Based Analytics API Endpoints
@app.get("/api/analytics/daily-sales")
def get_daily_sales_analytics(days: int = 7, db: Session = Depends(get_db)):
    from services import get_daily_sales_summary
    return get_daily_sales_summary(db, days)

@app.get("/api/analytics/hourly-pattern")
def get_hourly_sales_pattern(date_filter: Optional[date] = None, db: Session = Depends(get_db)):
    from services import get_hourly_sales_pattern
    return get_hourly_sales_pattern(db, date_filter)

@app.get("/api/analytics/weekly-payments")
def get_weekly_payments_analytics(weeks: int = 4, db: Session = Depends(get_db)):
    from services import get_weekly_payment_summary
    return get_weekly_payment_summary(db, weeks)

@app.get("/api/analytics/monthly-trends")
def get_monthly_trends_analytics(months: int = 6, db: Session = Depends(get_db)):
    from services import get_monthly_trends
    return get_monthly_trends(db, months)

@app.get("/api/analytics/client-timeline/{client_id}")
def get_client_timeline(client_id: int, db: Session = Depends(get_db)):
    from services import get_client_payment_timeline
    return get_client_payment_timeline(db, client_id)

# Web Dashboard Routes

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    clients = get_clients(db)
    balances = get_outstanding_balances(db)
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "clients": clients,
        "balances": balances
    })

@app.get("/clients", response_class=HTMLResponse)
async def clients_page(request: Request, db: Session = Depends(get_db)):
    clients = get_clients(db)
    balances = get_outstanding_balances(db)
    return templates.TemplateResponse("clients.html", {
        "request": request,
        "clients": clients,
        "balances": balances
    })

@app.get("/sales", response_class=HTMLResponse)
async def sales_page(request: Request, db: Session = Depends(get_db)):
    clients = get_clients(db)
    inventory = get_inventory(db)
    sales = get_sales(db)
    
    # Add payment details to each sale for the template
    sales_with_details = []
    for sale in sales:
        payment_details = get_sale_payment_details(db, sale)
        # Convert sale to dict and add payment details
        sale_dict = {
            'id': sale.id,
            'invoice_number': sale.invoice_number,
            'client_id': sale.client_id,
            'product_name': sale.product_name,
            'quantity': sale.quantity,
            'unit_price': sale.unit_price,
            'total_amount': sale.total_amount,
            'is_credit': sale.is_credit,
            'date_time': sale.date_time,
            'created_at': sale.created_at,
            **payment_details  # Add payment details
        }
        sales_with_details.append(sale_dict)
    
    return templates.TemplateResponse("sales.html", {
        "request": request,
        "clients": clients,
        "inventory": inventory,
        "sales": sales_with_details
    })

@app.get("/payments", response_class=HTMLResponse)
async def payments_page(request: Request, db: Session = Depends(get_db)):
    clients = get_clients(db)
    payments = get_payments(db)
    balances = get_outstanding_balances(db)
    
    # Convert to dictionaries for JSON serialization
    balances_dict = []
    for balance in balances:
        balances_dict.append({
            "client_id": balance.client_id,
            "client_name": balance.client_name,
            "phone": balance.phone,
            "total_sales": float(balance.total_sales),
            "total_payments": float(balance.total_payments),
            "outstanding_balance": float(balance.outstanding_balance)
        })
    
    return templates.TemplateResponse("payments.html", {
        "request": request,
        "clients": clients,
        "payments": payments,
        "balances": balances_dict
    })

@app.get("/inventory", response_class=HTMLResponse)
async def inventory_page(request: Request, db: Session = Depends(get_db)):
    inventory = get_inventory(db)
    return templates.TemplateResponse("inventory.html", {
        "request": request,
        "inventory": inventory
    })

@app.get("/reports", response_class=HTMLResponse)
async def reports_page(request: Request, db: Session = Depends(get_db)):
    balances = get_outstanding_balances(db)
    top_customers = get_top_customers(db)
    sales_summary = get_sales_summary(db)
    return templates.TemplateResponse("reports.html", {
        "request": request,
        "balances": balances,
        "top_customers": top_customers,
        "sales_summary": sales_summary
    })

@app.get("/invoices", response_class=HTMLResponse)
async def invoices_page(request: Request, db: Session = Depends(get_db)):
    sales = get_sales(db)
    clients = get_clients(db)
    
    # Convert sales to dictionaries for JSON serialization
    sales_dict = []
    for sale in sales:
        # Format date nicely for display
        formatted_date = sale.date_time.strftime('%Y-%m-%d %H:%M') if sale.date_time else "N/A"
        
        sales_dict.append({
            "id": sale.id,
            "client_id": sale.client_id,
            "invoice_number": sale.invoice_number,
            "product_name": sale.product_name,
            "quantity": sale.quantity,
            "unit_price": float(sale.unit_price),
            "total_amount": float(sale.total_amount),
            "date": sale.date_time.isoformat() if sale.date_time else None,
            "formatted_date": formatted_date,
            "is_credit": sale.is_credit,
            "created_at": sale.created_at.isoformat() if sale.created_at else None
        })
    
    # Convert clients to dictionaries for JSON serialization
    clients_dict = []
    for client in clients:
        clients_dict.append({
            "id": client.id,
            "name": client.name,
            "phone": client.phone,
            "address": client.address
        })
    
    return templates.TemplateResponse("invoices.html", {
        "request": request,
        "sales": sales_dict,
        "clients": clients_dict
    })

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)

# Vercel handler
handler = app