#!/usr/bin/env python3
"""
Debug Password Hashing Issues
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/backend/.env')

MONGO_URL = os.environ['MONGO_URL']
DB_NAME = os.environ['DB_NAME']

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def debug_passwords():
    """Debug password hashing and verification"""
    
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    print("="*60)
    print("DEBUGGING PASSWORD ISSUES")
    print("="*60)
    
    # Check both users
    users_to_check = [
        {"email": "whitesoilrealty@gmail.com", "password": "5841741123Aa@"},
        {"email": "atulgoswami4242@gmail.com", "password": "Test@123"},
        {"email": "admin@estatecoin.com", "password": "Admin@123456"}  # Working one for comparison
    ]
    
    for user_info in users_to_check:
        email = user_info["email"]
        password = user_info["password"]
        
        print(f"\n--- Checking {email} ---")
        
        user_doc = await db.users.find_one({"email": email})
        
        if user_doc:
            print(f"✅ User exists in database")
            print(f"User ID: {user_doc.get('id')}")
            print(f"Role: {user_doc.get('role')}")
            print(f"Username: {user_doc.get('username')}")
            
            stored_hash = user_doc.get('hashedPassword')
            if stored_hash:
                print(f"✅ Has password hash")
                print(f"Hash starts with: {stored_hash[:20]}...")
                
                # Test password verification
                is_valid = pwd_context.verify(password, stored_hash)
                print(f"Password verification: {'✅ VALID' if is_valid else '❌ INVALID'}")
                
                if not is_valid:
                    # Try creating a new hash and see if it works
                    new_hash = pwd_context.hash(password)
                    print(f"New hash would be: {new_hash[:20]}...")
                    
                    # Test the new hash
                    new_is_valid = pwd_context.verify(password, new_hash)
                    print(f"New hash verification: {'✅ VALID' if new_is_valid else '❌ INVALID'}")
                    
                    # Update the user with the new hash
                    await db.users.update_one(
                        {"email": email},
                        {"$set": {"hashedPassword": new_hash}}
                    )
                    print(f"✅ Updated password hash for {email}")
                
            else:
                print(f"❌ No password hash found")
                
                # Create a hash
                new_hash = pwd_context.hash(password)
                await db.users.update_one(
                    {"email": email},
                    {"$set": {"hashedPassword": new_hash}}
                )
                print(f"✅ Created password hash for {email}")
        else:
            print(f"❌ User not found in database")
    
    client.close()
    
    print("\n" + "="*60)
    print("PASSWORD DEBUG COMPLETED")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(debug_passwords())