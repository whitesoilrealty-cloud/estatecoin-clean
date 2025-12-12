#!/usr/bin/env python3
"""
Fix Admin User - Create or Update Secondary Admin and Client User
"""

import asyncio
import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
import uuid

# Load environment variables
load_dotenv('/app/backend/.env')

# MongoDB connection
MONGO_URL = os.environ['MONGO_URL']
DB_NAME = os.environ['DB_NAME']

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def fix_users():
    """Fix or create the missing users"""
    
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    print("="*60)
    print("FIXING ADMIN AND CLIENT USERS")
    print("="*60)
    
    # 1. Fix secondary admin user
    admin_email = "whitesoilrealty@gmail.com"
    admin_password = "5841741123Aa@"
    
    print(f"\n--- Checking secondary admin: {admin_email} ---")
    
    existing_admin = await db.users.find_one({"email": admin_email})
    
    if existing_admin:
        print("✅ Secondary admin user exists")
        print(f"Current role: {existing_admin.get('role')}")
        print(f"Has password hash: {'hashedPassword' in existing_admin}")
        
        # Update password hash and ensure admin role
        hashed_password = pwd_context.hash(admin_password)
        
        await db.users.update_one(
            {"email": admin_email},
            {"$set": {
                "hashedPassword": hashed_password,
                "role": "admin",
                "updatedAt": datetime.utcnow()
            }}
        )
        print(f"✅ Updated secondary admin password and role")
        
    else:
        print("❌ Secondary admin user doesn't exist, creating...")
        
        hashed_password = pwd_context.hash(admin_password)
        
        admin_user = {
            "id": str(uuid.uuid4()),
            "email": admin_email,
            "username": "whitesoil_admin",
            "hashedPassword": hashed_password,
            "balance": 0.0,
            "twoFactorSecret": None,
            "twoFactorEnabled": False,
            "aadharNumber": None,
            "panNumber": None,
            "fullName": "WhiteSoil Realty Admin",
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
        print(f"✅ Created secondary admin user: {admin_email}")
    
    # 2. Fix client user
    client_email = "atulgoswami4242@gmail.com"
    client_password = "Test@123"
    
    print(f"\n--- Checking client user: {client_email} ---")
    
    existing_client = await db.users.find_one({"email": client_email})
    
    if existing_client:
        print("✅ Client user exists")
        print(f"Current role: {existing_client.get('role')}")
        print(f"Has password hash: {'hashedPassword' in existing_client}")
        
        # Update password hash
        hashed_password = pwd_context.hash(client_password)
        
        await db.users.update_one(
            {"email": client_email},
            {"$set": {
                "hashedPassword": hashed_password,
                "role": "user",  # Ensure it's not admin
                "updatedAt": datetime.utcnow()
            }}
        )
        print(f"✅ Updated client user password")
        
    else:
        print("❌ Client user doesn't exist, creating...")
        
        hashed_password = pwd_context.hash(client_password)
        
        client_user = {
            "id": str(uuid.uuid4()),
            "email": client_email,
            "username": "atulgoswami4242",
            "hashedPassword": hashed_password,
            "balance": 0.0,
            "twoFactorSecret": None,
            "twoFactorEnabled": False,
            "aadharNumber": None,
            "panNumber": None,
            "fullName": "Atul Goswami",
            "dateOfBirth": None,
            "address": None,
            "phone": "9999999999",
            "kycStatus": "pending",
            "kycVerifiedAt": None,
            "role": "user",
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
        
        await db.users.insert_one(client_user)
        print(f"✅ Created client user: {client_email}")
    
    client.close()
    
    print("\n" + "="*60)
    print("USER FIXES COMPLETED")
    print("="*60)

def test_fixed_users():
    """Test the fixed users"""
    
    load_dotenv('/app/frontend/.env')
    REACT_APP_BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL')
    API_BASE = f"{REACT_APP_BACKEND_URL}/api"
    
    print("\n" + "="*60)
    print("TESTING FIXED USERS")
    print("="*60)
    
    # Test secondary admin
    print("\n--- Testing Secondary Admin ---")
    response = requests.post(f"{API_BASE}/auth/login", json={
        "email": "whitesoilrealty@gmail.com",
        "password": "5841741123Aa@"
    })
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        user = data.get('user', {})
        print(f"✅ SUCCESS - Role: {user.get('role')}, Email: {user.get('email')}")
    else:
        print(f"❌ FAILED - {response.text}")
    
    # Test client user
    print("\n--- Testing Client User ---")
    response = requests.post(f"{API_BASE}/auth/login", json={
        "email": "atulgoswami4242@gmail.com",
        "password": "Test@123"
    })
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        user = data.get('user', {})
        print(f"✅ SUCCESS - Role: {user.get('role')}, Email: {user.get('email')}")
    else:
        print(f"❌ FAILED - {response.text}")

if __name__ == "__main__":
    # Fix users
    asyncio.run(fix_users())
    
    # Test fixed users
    test_fixed_users()