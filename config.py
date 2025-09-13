import os
from dotenv import load_dotenv

load_dotenv()

# Use environment variable for production, fallback to local for development
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    # Check if we're in a production environment
    if os.getenv("RAILWAY_ENVIRONMENT") or os.getenv("VERCEL") or os.getenv("RENDER"):
        # In production but no DATABASE_URL - this is an error
        raise ValueError("DATABASE_URL environment variable is required in production but not set!")
    else:
        # Local development database
        DATABASE_URL = "postgresql://postgres:Peekay1104@localhost/business_manager"
        print("⚠️  Using local database. Set DATABASE_URL environment variable for production.")

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Business information for invoices
BUSINESS_NAME = os.getenv("BUSINESS_NAME", "Emjack Mart")
BUSINESS_ADDRESS = os.getenv("BUSINESS_ADDRESS", "Your Business Address, Accra, Ghana")
BUSINESS_PHONE = os.getenv("BUSINESS_PHONE", "+233 XX XXX XXXX")
BUSINESS_EMAIL = os.getenv("BUSINESS_EMAIL", "info@yourbusiness.com")