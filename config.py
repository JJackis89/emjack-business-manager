import os
from dotenv import load_dotenv

load_dotenv()

# Use environment variable for production, fallback to local for development
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    # Local development database
    DATABASE_URL = "postgresql://username:password@localhost/business_manager"

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Business information for invoices
BUSINESS_NAME = "Emjack Mart"
BUSINESS_ADDRESS = "Your Business Address, Accra, Ghana"
BUSINESS_PHONE = "+233 XX XXX XXXX"
BUSINESS_EMAIL = "info@yourbusiness.com"