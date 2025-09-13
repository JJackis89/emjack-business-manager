# Business Manager - Ghana Retail Application

A comprehensive FastAPI + PostgreSQL business management application designed for small retail businesses in Ghana.

## Features

### 📊 Business Management
- **Client Management**: Add, edit, and track customer information
- **Sales Tracking**: Record sales with automatic inventory updates
- **Payment Processing**: Track payments and outstanding balances
- **Inventory Management**: Monitor stock levels and product information
- **Invoice Generation**: Create professional PDF invoices in Ghanaian Cedis (₵)

### 📈 Reporting & Analytics
- Outstanding balances per client
- Daily/weekly/monthly sales summaries
- Top customers by purchase volume
- Inventory status and low stock alerts
- Custom date range reports

### 💰 Ghanaian Cedis Support
- All monetary values displayed with ₵ symbol
- Proper formatting with thousands separators
- Credit and cash sale tracking
- Outstanding balance calculations

### 🖥️ Web Interface
- Responsive dashboard for all devices
- Bootstrap-powered modern UI
- Real-time updates and interactive forms
- PDF invoice preview and download

## Requirements

- Python 3.8+
- PostgreSQL 12+
- Modern web browser

## Installation

1. **Clone or download the project files**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up PostgreSQL database**:
   - Create a new PostgreSQL database
   - Update the `.env` file with your database credentials

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and update:
   - `DATABASE_URL`: Your PostgreSQL connection string
   - `SECRET_KEY`: A secure secret key for sessions
   - Business information for invoices

5. **Initialize the database with sample data**:
   ```bash
   python init_db.py
   ```

6. **Run the application**:
   ```bash
   python main.py
   ```

7. **Access the application**:
   - Web Dashboard: http://localhost:8001/dashboard
   - API Documentation: http://localhost:8001/docs

## Database Configuration

Update your `.env` file with your PostgreSQL credentials:

```env
DATABASE_URL=postgresql://username:password@localhost/business_manager
SECRET_KEY=your-super-secret-key-change-this-in-production
BUSINESS_NAME=Your Business Name
BUSINESS_ADDRESS=Your Business Address, Accra, Ghana
BUSINESS_PHONE=+233 XX XXX XXXX
BUSINESS_EMAIL=info@yourbusiness.com
```

## API Endpoints

### Clients
- `POST /api/clients` - Create a new client
- `GET /api/clients` - List all clients
- `GET /api/clients/{id}` - Get client by ID
- `PUT /api/clients/{id}` - Update client
- `DELETE /api/clients/{id}` - Delete client

### Sales
- `POST /api/sales` - Record a new sale
- `GET /api/sales` - List all sales
- `GET /api/sales/{id}` - Get sale by ID

### Payments
- `POST /api/payments` - Record a payment
- `GET /api/payments` - List all payments

### Inventory
- `GET /api/inventory` - List all inventory items
- `POST /api/inventory` - Add new inventory item
- `PUT /api/inventory/{id}` - Update inventory item
- `DELETE /api/inventory/{id}` - Delete inventory item

### Reports
- `GET /api/reports/outstanding-balances` - Outstanding balances by client
- `GET /api/reports/sales-summary` - Sales summary with date filters
- `GET /api/reports/top-customers` - Top customers by purchase volume

### Invoices
- `GET /api/invoices/{sale_id}` - Generate PDF invoice for a sale

## Web Dashboard Pages

- **Dashboard** (`/dashboard`) - Overview with key metrics
- **Clients** (`/clients`) - Client management
- **Sales** (`/sales`) - Sales recording and history
- **Payments** (`/payments`) - Payment tracking
- **Inventory** (`/inventory`) - Stock management
- **Reports** (`/reports`) - Business analytics
- **Invoices** (`/invoices`) - Invoice generation and download

## Sample Data

The `init_db.py` script creates sample data including:
- 8 sample clients with Ghana phone numbers and addresses
- 10 common retail products (rice, cooking oil, sugar, etc.)
- ~60-90 sales transactions over the past 30 days
- Payment records for 70% of credit sales

## Business Logic

### Sales Processing
1. Validates product availability in inventory
2. Calculates total amount automatically
3. Generates unique invoice numbers
4. Updates inventory stock quantities
5. Sets sale date/time automatically
6. Supports both cash and credit sales

### Payment Processing
1. Associates payments with clients and specific sales
2. Calculates outstanding balances automatically
3. Tracks payment history with notes
4. Updates client credit status

### Invoice Generation
1. Professional PDF invoices with business branding
2. Includes all sale details and payment history
3. Shows outstanding balances for credit sales
4. Formatted in Ghanaian Cedis with proper symbols

## Customization

### Business Information
Update the business details in your `.env` file:
- `BUSINESS_NAME`: Your business name
- `BUSINESS_ADDRESS`: Your complete address
- `BUSINESS_PHONE`: Your contact phone
- `BUSINESS_EMAIL`: Your business email

### Currency and Formatting
The application is designed for Ghana and uses:
- Ghanaian Cedis (₵) symbol
- Thousands separators for large amounts
- Two decimal places for all monetary values

## Security Features

- Environment variable configuration
- SQL injection protection via SQLAlchemy ORM
- Input validation with Pydantic schemas
- XSS protection in templates

## Browser Support

- Chrome 60+
- Firefox 60+
- Safari 12+
- Edge 79+

## Troubleshooting

### Database Connection Issues
1. Ensure PostgreSQL is running
2. Verify database credentials in `.env`
3. Check if the database exists
4. Ensure the user has proper permissions

### PDF Generation Issues
1. Ensure WeasyPrint dependencies are installed
2. Check system fonts for proper rendering
3. Verify template files exist in `/templates`

### Port Already in Use
If port 8001 is busy, modify the port in `main.py`:
```python
uvicorn.run(app, host="0.0.0.0", port=8003)  # Change port
```

## Development

### Adding New Features
1. Add database models in `models.py`
2. Create Pydantic schemas in `schemas.py`
3. Implement business logic in `services.py`
4. Add API endpoints in `main.py`
5. Create web templates in `/templates`

### Database Migrations
For production deployments, consider using Alembic for database migrations:
```bash
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

## License

This project is provided as-is for educational and business use.

## Support

For customization and support, please contact the developer or refer to the FastAPI and SQLAlchemy documentation for advanced features.

---

**Built with ❤️ for Ghana's small businesses**