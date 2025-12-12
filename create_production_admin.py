#!/usr/bin/env python3
"""
Production Admin Setup Script for EstateCoin
Run this script in your PRODUCTION environment to create admin account

This script can be run via:
1. Emergent deployment console/terminal
2. SSH into production server
3. Deployment hooks/initialization scripts
"""

import asyncio
import os
import sys
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime
import uuid

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def create_production_admin():
    """
    Create admin account in production database
    Reads database connection from environment variables
    """
    
    # Get database configuration from environment
    MONGO_URL = os.environ.get('MONGO_URL')
    DB_NAME = os.environ.get('DB_NAME')
    
    if not MONGO_URL:
        print("❌ ERROR: MONGO_URL environment variable not set!")
        print("Please set MONGO_URL in your production deployment settings")
        sys.exit(1)
    
    if not DB_NAME:
        print("❌ ERROR: DB_NAME environment variable not set!")
        print("Please set DB_NAME in your production deployment settings")
        sys.exit(1)
    
    print("="*60)
    print("🚀 PRODUCTION ADMIN ACCOUNT SETUP")
    print("="*60)
    print(f"Database: {DB_NAME}")
    print(f"Connection: {MONGO_URL[:30]}..." if len(MONGO_URL) > 30 else f"Connection: {MONGO_URL}")
    print("="*60)
    
    try:
        # Connect to production database
        print("\n📡 Connecting to production database...")
        client = AsyncIOMotorClient(MONGO_URL)
        db = client[DB_NAME]
        
        # Test connection
        await db.command('ping')
        print("✅ Database connection successful!")
        
        # Admin credentials
        admin_email = "whitesoilrealty@gmail.com"
        admin_password = "5841741123Aa@"
        admin_username = "atul_admin"
        admin_name = "Atul - EstateCoin Admin"
        
        # Check if admin already exists
        print(f"\n🔍 Checking if admin account exists...")
        existing_admin = await db.users.find_one({"email": admin_email})
        
        if existing_admin:
            print(f"\n⚠️  Admin user already exists!")
            print(f"Email: {admin_email}")
            print(f"Would you like to:")
            print("1. Update password and ensure admin role")
            print("2. Skip (admin already configured)")
            
            # For automated scripts, auto-update
            print("\n🔄 Auto-updating admin account...")
            
            hashed_password = pwd_context.hash(admin_password)
            
            result = await db.users.update_one(
                {"email": admin_email},
                {"$set": {
                    "hashedPassword": hashed_password,
                    "role": "admin",
                    "kycStatus": "verified",
                    "kycVerifiedAt": datetime.utcnow(),
                    "updatedAt": datetime.utcnow()
                }}
            )
            
            print(f"\n✅ Admin account updated!")
            print(f"   - Password reset: ✅")
            print(f"   - Admin role confirmed: ✅")
            print(f"   - KYC verified: ✅")
            
        else:
            # Create new admin user
            print(f"\n🆕 Creating new admin account...")
            
            hashed_password = pwd_context.hash(admin_password)
            
            admin_user = {
                "id": str(uuid.uuid4()),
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
                "phone": None,
                "kycStatus": "verified",
                "kycVerifiedAt": datetime.utcnow(),
                "role": "admin",
                "termsAccepted": True,
                "termsAcceptedAt": datetime.utcnow(),
                "termsAcceptedIp": "127.0.0.1",
                "bankAccountNumber": None,
                "bankIfscCode": None,
                "bankAccountHolderName": None,
                "bankName": None,
                "upiId": None,
                "paymentDetailsVerified": False,
                "referralCode": None,
                "referredBy": None,
                "createdAt": datetime.utcnow(),
                "updatedAt": datetime.utcnow()
            }
            
            await db.users.insert_one(admin_user)
            print(f"✅ Admin user created successfully!")
        
        print("\n" + "="*60)
        print("✅ PRODUCTION ADMIN SETUP COMPLETE!")
        print("="*60)
        print(f"\n📧 Email: {admin_email}")
        print(f"🔑 Password: {admin_password}")
        print(f"👤 Username: {admin_username}")
        print(f"🏢 Role: ADMIN")
        print(f"\n🔗 Login URL: https://estatecoin.in/login")
        print(f"🔗 Admin Panel: https://estatecoin.in/admin")
        print("\n⚠️  IMPORTANT:")
        print("   1. Save these credentials securely")
        print("   2. Change password after first login")
        print("   3. Enable 2FA for additional security")
        print("\n" + "="*60)
        
        client.close()
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: Failed to create admin account")
        print(f"Error details: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Verify MONGO_URL is correct")
        print("2. Check database connection/permissions")
        print("3. Ensure database is accessible from production server")
        return False

if __name__ == "__main__":
    print("\n🚀 Starting production admin setup...")
    success = asyncio.run(create_production_admin())
    sys.exit(0 if success else 1)
