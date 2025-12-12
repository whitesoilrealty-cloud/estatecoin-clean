"""
Create Admin User for EstateCoin Platform
Run this script to create/update admin credentials
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def create_admin():
    # Get MongoDB connection
    MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    DB_NAME = os.environ.get('DB_NAME', 'test_database')
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    # Admin credentials
    admin_email = "admin@estatecoin.com"
    admin_password = "Admin@123456"  # CHANGE THIS PASSWORD!
    admin_username = "admin"
    admin_name = "EstateCoin Admin"
    
    # Check if admin exists
    existing_admin = await db.users.find_one({"email": admin_email})
    
    if existing_admin:
        print(f"\n✅ Admin user already exists!")
        print(f"Email: {admin_email}")
        print(f"Username: {admin_username}")
        print(f"\nTo reset password, delete the user and run this script again.")
        return
    
    # Create admin user
    hashed_password = pwd_context.hash(admin_password)
    
    admin_user = {
        "id": "admin-estatecoin-2025",
        "email": admin_email,
        "username": admin_username,
        "hashedPassword": hashed_password,
        "balance": 0.0,
        "twoFactorSecret": None,
        "twoFactorEnabled": False,
        "aadharNumber": None,
        "panNumber": None,
        "fullName": admin_name,
        "dateOfBirth": None,
        "address": None,
        "phone": "9999999999",
        "kycStatus": "verified",
        "kycVerifiedAt": datetime.utcnow(),
        "role": "admin",  # Admin role
        "termsAccepted": True,
        "termsAcceptedAt": datetime.utcnow(),
        "termsAcceptedIp": "127.0.0.1",
        "bankAccountNumber": None,
        "bankIfscCode": None,
        "bankAccountHolderName": None,
        "bankName": None,
        "upiId": None,
        "paymentDetailsVerified": False,
        "createdAt": datetime.utcnow(),
        "updatedAt": datetime.utcnow()
    }
    
    await db.users.insert_one(admin_user)
    
    print("\n" + "="*60)
    print("✅ ADMIN USER CREATED SUCCESSFULLY!")
    print("="*60)
    print(f"\n📧 Email: {admin_email}")
    print(f"👤 Username: {admin_username}")
    print(f"🔑 Password: {admin_password}")
    print(f"\n⚠️  IMPORTANT: Please change the password after first login!")
    print("\n🔗 Login URL: http://localhost:3000/login")
    print("\n📋 Admin Pages Available:")
    print("   • /admin/properties - Add/Edit Properties")
    print("   • /admin/deposits - Accept Payment Deposits")
    print("   • /admin/kyc - Manage KYC Requests")
    print("   • /admin/orders - Manage Orders")
    print("   • /admin/payment-settings - Payment Gateway Settings")
    print("   • /admin/rental-income - Rental Income Distribution")
    print("   • /admin/logs - View User Activity Logs")
    print("\n" + "="*60)

if __name__ == "__main__":
    asyncio.run(create_admin())
