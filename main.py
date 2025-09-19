from fastapi import FastAPI, Request, Depends, HTTPException, Form
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date
import uvicorn
import json
from collections import defaultdict
from dateutil.relativedelta import relativedelta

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

def get_monthly_chart_data(db: Session):
    """Generate monthly sales and client data for charts"""
    try:
        from collections import defaultdict
        from datetime import datetime
        
        # Get actual sales and clients from database
        all_sales = db.query(Sale).all()
        all_clients = db.query(Client).all()
        
        print(f"DEBUG: Found {len(all_sales)} sales, {len(all_clients)} clients")
        
        # Group sales by month
        monthly_sales = defaultdict(float)
        for sale in all_sales:
            month_key = sale.date_time.strftime('%Y-%m')
            monthly_sales[month_key] += float(sale.total_amount)
            print(f"DEBUG: Sale {sale.product_name} on {sale.date_time} -> {month_key}: GH{sale.total_amount}")
        
        # Group clients by month (based on creation date if available)
        monthly_clients = defaultdict(int)
        for client in all_clients:
            # For now, assume all clients were added in July since we don't have creation dates
            month_key = '2025-07'  # You can modify this if you add created_at field to Client model
            monthly_clients[month_key] += 1
        
        # Create data arrays for the last 6 months
        labels = ['Apr 2025', 'May 2025', 'Jun 2025', 'Jul 2025', 'Aug 2025', 'Sep 2025']
        month_keys = ['2025-04', '2025-05', '2025-06', '2025-07', '2025-08', '2025-09']
        
        sales_data = []
        clients_data = []
        
        for month_key in month_keys:
            sales_amount = monthly_sales.get(month_key, 0)
            client_count = monthly_clients.get(month_key, 0)
            sales_data.append(sales_amount)
            clients_data.append(client_count)
            print(f"DEBUG: {month_key} -> Sales: GH{sales_amount}, Clients: {client_count}")
        
        print(f"DEBUG: Final chart data - Sales: {sales_data}, Clients: {clients_data}")
        
        return {
            'labels': json.dumps(labels),
            'sales': json.dumps(sales_data),
            'clients': json.dumps(clients_data)
        }
    except Exception as e:
        print(f"Chart error: {e}")
        # Return empty data on error
        return {
            'labels': json.dumps(['Apr 2025', 'May 2025', 'Jun 2025', 'Jul 2025', 'Aug 2025', 'Sep 2025']),
            'sales': json.dumps([0, 0, 0, 0, 0, 0]),
            'clients': json.dumps([0, 0, 0, 0, 0, 0])
        }

@app.get("/test-chart", response_class=HTMLResponse)
async def test_chart(request: Request):
    """Test chart endpoint with hardcoded data"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Chart Test</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            body { font-family: Arial, sans-serif; padding: 20px; }
            .chart-container { width: 80%; height: 400px; margin: 20px auto; }
        </style>
    </head>
    <body>
        <h1>Chart.js Test</h1>
        <div class="chart-container">
            <canvas id="testChart"></canvas>
        </div>
        
        <script>
            console.log('Chart.js version:', Chart.version);
            
            const ctx = document.getElementById('testChart').getContext('2d');
            const chart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: ['Apr 2025', 'May 2025', 'Jun 2025', 'Jul 2025', 'Aug 2025', 'Sep 2025'],
                    datasets: [{
                        label: 'Test Sales Data',
                        data: [0, 0, 0, 1008, 302, 130],
                        backgroundColor: [
                            'rgba(54, 162, 235, 0.8)',
                            'rgba(54, 162, 235, 0.8)',
                            'rgba(54, 162, 235, 0.8)',
                            'rgba(75, 192, 192, 0.8)',
                            'rgba(255, 206, 86, 0.8)',
                            'rgba(153, 102, 255, 0.8)'
                        ],
                        borderColor: [
                            'rgba(54, 162, 235, 1)',
                            'rgba(54, 162, 235, 1)',
                            'rgba(54, 162, 235, 1)',
                            'rgba(75, 192, 192, 1)',
                            'rgba(255, 206, 86, 1)',
                            'rgba(153, 102, 255, 1)'
                        ],
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        title: {
                            display: true,
                            text: 'Monthly Sales Test (GH₵)',
                            font: { size: 16 }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            title: {
                                display: true,
                                text: 'Sales Amount (GH₵)'
                            },
                            ticks: {
                                callback: function(value) {
                                    return '₵' + value.toLocaleString();
                                }
                            }
                        },
                        x: {
                            title: {
                                display: true,
                                text: 'Month'
                            }
                        }
                    }
                }
            });
            
            console.log('Chart created successfully!');
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/debug-chart", response_class=HTMLResponse)
async def debug_chart(request: Request, db: Session = Depends(get_db)):
    """Debug chart data"""
    chart_data = get_monthly_chart_data(db)
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head><title>Chart Debug</title></head>
    <body>
        <h1>Chart Data Debug</h1>
        <h2>Raw Template Variables:</h2>
        <pre>
monthly_labels = {chart_data['labels']}
monthly_sales = {chart_data['sales']}
monthly_clients = {chart_data['clients']}
        </pre>
        
        <h2>Parsed JavaScript Arrays:</h2>
        <script>
            const labels = {chart_data['labels']};
            const sales = {chart_data['sales']};
            const clients = {chart_data['clients']};
            
            document.write('<p>Labels: ' + JSON.stringify(labels) + '</p>');
            document.write('<p>Sales: ' + JSON.stringify(sales) + '</p>');
            document.write('<p>Clients: ' + JSON.stringify(clients) + '</p>');
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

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
    
    # Get monthly chart data
    chart_data = get_monthly_chart_data(db)
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "clients": clients,  # Pass the actual clients array
        "total_clients": total_clients,
        "total_sales": total_sales,
        "total_revenue": total_revenue,
        "pending_payments": pending_payments,
        "balances": pending_payments,  # Add this for template compatibility
        "low_stock_items": low_stock_items,
        "recent_sales": recent_sales,
        "monthly_labels": chart_data['labels'],
        "monthly_sales": chart_data['sales'],
        "monthly_clients": chart_data['clients']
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
def get_sales_endpoint(client_id: Optional[int] = None, db: Session = Depends(get_db)):
    sales = get_sales(db)
    
    # Filter by client_id if provided
    if client_id:
        sales = [sale for sale in sales if sale.client_id == client_id]
    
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
    created_payment = create_payment(db, payment)
    return created_payment

@app.get("/api/payments", response_model=List[PaymentResponse])
def get_payments_endpoint(db: Session = Depends(get_db)):
    return get_payments(db)

# Payment Receipt endpoints
@app.get("/api/payments/{payment_id}/receipt")
def generate_payment_receipt_endpoint(payment_id: int, db: Session = Depends(get_db)):
    from services import generate_payment_receipt
    
    receipt_path = generate_payment_receipt(db, payment_id)
    if not receipt_path:
        raise HTTPException(status_code=404, detail="Payment not found or receipt generation failed")
    
    # Get payment and client info for filename
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    client = db.query(Client).filter(Client.id == payment.client_id).first()
    client_name_clean = "".join(c for c in client.name if c.isalnum() or c in (' ', '-', '_')).rstrip().replace(' ', '_')
    receipt_number = f"REC-{payment.id:06d}-{payment.date_time.strftime('%Y%m%d')}"
    
    return FileResponse(receipt_path, media_type="text/html", filename=f"Receipt_{client_name_clean}_{receipt_number}.html")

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
    
    # Get client name for filename
    sale = db.query(Sale).filter(Sale.id == sale_id).first()
    client = db.query(Client).filter(Client.id == sale.client_id).first()
    client_name_clean = "".join(c for c in client.name if c.isalnum() or c in (' ', '-', '_')).rstrip().replace(' ', '_')
    
    return FileResponse(html_path, media_type="text/html", filename=f"Invoice_{client_name_clean}_{sale.invoice_number}.html")

@app.get("/api/invoices/{sale_id}/pdf")
def generate_invoice_pdf_endpoint(sale_id: int, db: Session = Depends(get_db)):
    from services import generate_invoice_pdf_format
    
    pdf_path = generate_invoice_pdf_format(db, sale_id)
    if not pdf_path:
        raise HTTPException(status_code=404, detail="Sale not found")
    
    # Get client name for filename
    sale = db.query(Sale).filter(Sale.id == sale_id).first()
    client = db.query(Client).filter(Client.id == sale.client_id).first()
    client_name_clean = "".join(c for c in client.name if c.isalnum() or c in (' ', '-', '_')).rstrip().replace(' ', '_')
    
    # Determine media type based on file extension
    media_type = "application/pdf" if pdf_path.endswith('.pdf') else "text/html"
    filename = f"Invoice_{client_name_clean}_{sale.invoice_number}.pdf" if pdf_path.endswith('.pdf') else f"Invoice_{client_name_clean}_{sale.invoice_number}.html"
    
    return FileResponse(pdf_path, media_type=media_type, filename=filename)

@app.get("/api/invoices/{sale_id}/jpg")
def generate_invoice_jpg_endpoint(sale_id: int, db: Session = Depends(get_db)):
    from services import generate_invoice_jpg_format
    
    jpg_path = generate_invoice_jpg_format(db, sale_id)
    if not jpg_path:
        raise HTTPException(status_code=404, detail="Sale not found or JPG generation failed")
    
    # Get client name for filename
    sale = db.query(Sale).filter(Sale.id == sale_id).first()
    client = db.query(Client).filter(Client.id == sale.client_id).first()
    client_name_clean = "".join(c for c in client.name if c.isalnum() or c in (' ', '-', '_')).rstrip().replace(' ', '_')
    
    return FileResponse(jpg_path, media_type="image/jpeg", filename=f"Invoice_{client_name_clean}_{sale.invoice_number}.jpg")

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
    # Get dashboard data using available functions (same as root route)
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
    
    # Get monthly chart data
    chart_data = get_monthly_chart_data(db)
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "clients": clients,  # Pass the actual clients array
        "total_clients": total_clients,
        "total_sales": total_sales,
        "total_revenue": total_revenue,
        "pending_payments": pending_payments,
        "balances": pending_payments,  # Add this for template compatibility
        "low_stock_items": low_stock_items,
        "recent_sales": recent_sales,
        "monthly_labels": chart_data['labels'],
        "monthly_sales": chart_data['sales'],
        "monthly_clients": chart_data['clients']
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

# Backup and Data Protection Endpoints
@app.post("/api/backup")
async def create_backup_endpoint(db: Session = Depends(get_db)):
    """Create a backup of all business data"""
    import backup
    backup_file = backup.create_backup()
    if backup_file:
        return {"success": True, "backup_file": backup_file, "message": "Backup created successfully"}
    else:
        raise HTTPException(status_code=500, detail="Backup creation failed")

@app.get("/api/backup/download")
async def download_latest_backup():
    """Download the latest backup file"""
    import os
    import glob
    
    backup_dir = "backups"
    if not os.path.exists(backup_dir):
        raise HTTPException(status_code=404, detail="No backups found")
    
    # Find the latest backup file
    backup_files = glob.glob(f"{backup_dir}/backup_*.json")
    if not backup_files:
        raise HTTPException(status_code=404, detail="No backup files found")
    
    latest_backup = max(backup_files, key=os.path.getctime)
    
    return FileResponse(
        latest_backup,
        media_type="application/json",
        filename=os.path.basename(latest_backup)
    )

@app.get("/api/export/{format}")
async def export_data(format: str, db: Session = Depends(get_db)):
    """Export all data in CSV or JSON format"""
    if format not in ["csv", "json"]:
        raise HTTPException(status_code=400, detail="Format must be 'csv' or 'json'")
    
    # Get all data
    clients = get_clients(db, limit=10000)
    sales = get_sales(db, limit=10000)
    inventory = get_inventory(db, limit=10000)
    
    if format == "json":
        export_data = {
            "export_date": datetime.now().isoformat(),
            "clients": [{"id": c.id, "name": c.name, "phone": c.phone, "address": c.address} for c in clients],
            "sales": [{"id": s.id, "product_name": s.product_name, "quantity": s.quantity, 
                      "unit_price": float(s.unit_price), "total_amount": float(s.total_amount), 
                      "date_time": s.date_time.isoformat()} for s in sales],
            "inventory": [{"id": i.id, "product_name": i.product_name, "stock_quantity": i.stock_quantity, 
                          "unit_price": float(i.unit_price)} for i in inventory]
        }
        
        return JSONResponse(
            content=export_data,
            headers={"Content-Disposition": f"attachment; filename=emjack_data_{datetime.now().strftime('%Y%m%d')}.json"}
        )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)