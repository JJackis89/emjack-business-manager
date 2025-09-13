# 🏪 Emjack Business Manager

A comprehensive FastAPI-based business management system for small retail businesses in Ghana, featuring inventory management, sales tracking, client management, and partial payments system.

## ✨ Features

- **📊 Dashboard**: Real-time business overview with key metrics
- **👥 Client Management**: Track customers and their transaction history
- **🛒 Sales Management**: Record cash and credit sales with partial payment support
- **💰 Payment Tracking**: Manage payments and outstanding balances
- **📦 Inventory Management**: Track stock levels and product information
- **📱 Mobile Responsive**: Optimized for phones and tablets
- **🧾 Invoice Generation**: Professional invoices for all sales

## 🚀 Live Demo

Deploy to Vercel: [![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/yourusername/emjack-business-manager)

## 📋 Local Development

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Git

### Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/emjack-business-manager.git
   cd emjack-business-manager
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

4. **Initialize the database:**
   ```bash
   python init_db.py
   python add_products.py
   ```

5. **Run the application:**
   ```bash
   python -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload
   ```

6. **Open your browser:**
   Navigate to `http://localhost:8001`

## 🌐 Deployment to Vercel

### Step 1: Create GitHub Repository
1. Create a new repository on GitHub
2. Push your code:
   ```bash
   git remote add origin https://github.com/yourusername/emjack-business-manager.git
   git branch -M main
   git push -u origin main
   ```

### Step 2: Set Up Database
Choose one of these cloud PostgreSQL providers:

**Option A: Neon (Recommended)**
1. Sign up at [neon.tech](https://neon.tech)
2. Create a new project
3. Copy the connection string

**Option B: Supabase**
1. Sign up at [supabase.com](https://supabase.com)
2. Create a new project
3. Go to Settings → Database
4. Copy the connection string

### Step 3: Deploy to Vercel
1. Sign up at [vercel.com](https://vercel.com)
2. Click "New Project"
3. Import your GitHub repository
4. Add environment variables:
   - `DATABASE_URL`: Your PostgreSQL connection string
   - `SECRET_KEY`: A secure random string
5. Click "Deploy"

### Step 4: Initialize Production Database
After deployment, run the database initialization:
1. Go to your Vercel project dashboard
2. Open the Functions tab
3. Create a serverless function to run `init_db.py`

## 🛠️ Technology Stack

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL
- **Frontend**: HTML, CSS, JavaScript, Bootstrap 5
- **Templating**: Jinja2
- **ORM**: SQLAlchemy
- **Deployment**: Vercel (Serverless)

## 📱 Mobile Optimization

The application is fully optimized for mobile devices with:
- Responsive design using Bootstrap 5
- Touch-friendly interface
- Mobile-first navigation
- Optimized forms for small screens

## 💳 Payment System

Advanced partial payment support:
- Automatic payment status detection
- Outstanding balance calculations
- Payment history tracking
- Multiple payment records per sale

## 📊 Business Features

- **Real-time Dashboard**: Sales overview, outstanding payments, low stock alerts
- **Invoice Generation**: Professional invoices with business branding
- **Client Profiles**: Complete customer transaction history
- **Inventory Tracking**: Stock management with quantity alerts
- **Financial Reports**: Sales summaries and payment tracking

## 🔧 Configuration

Key configuration files:
- `vercel.json`: Vercel deployment configuration
- `requirements.txt`: Python dependencies
- `config.py`: Application settings
- `.env`: Environment variables (not committed)

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

For support and questions, please open an issue on GitHub.

---

**Made with ❤️ for small businesses in Ghana** 🇬🇭