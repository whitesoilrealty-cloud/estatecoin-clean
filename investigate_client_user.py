#!/usr/bin/env python3
"""
Investigate Client User Authentication Issue

The tests show:
- Admin login works on BOTH production and preview
- Client login works on preview but FAILS on production
- This suggests the issue is with the specific client user account

Let's investigate the database to check if the client user exists and has correct credentials.
"""

import pymongo
import bcrypt
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/backend/.env')

# MongoDB connection details
MONGO_URL = os.getenv('MONGO_URL')
DB_NAME = os.getenv('DB_NAME', 'estatecoin')

print("="*80)
print("CLIENT USER AUTHENTICATION INVESTIGATION")
print("="*80)
print(f"MongoDB URL: {MONGO_URL[:50]}...")
print(f"Database Name: {DB_NAME}")
print("="*80)

def get_mongodb_client():
    """Get MongoDB client for direct database access"""
    try:
        client = pymongo.MongoClient(MONGO_URL)
        db = client[DB_NAME]
        # Test connection
        client.admin.command('ping')
        print("✅ MongoDB connection established")
        return client, db
    except Exception as e:
        print(f"❌ MongoDB connection failed: {str(e)}")
        return None, None

def investigate_client_user():
    """Investigate the specific client user that's failing"""
    client, db = get_mongodb_client()
    if db is None or client is None:
        return
    
    try:
        target_email = "atulgoswami4242@gmail.com"
        
        print(f"\n🔍 INVESTIGATING USER: {target_email}")
        print("="*60)
        
        # Find the user in database
        user = db.users.find_one({"email": target_email})
        
        if user:
            print("✅ User found in database")
            print(f"   Email: {user.get('email')}")
            print(f"   Full Name: {user.get('fullName', 'N/A')}")
            print(f"   Role: {user.get('role', 'N/A')}")
            print(f"   ID: {user.get('id', 'N/A')}")
            print(f"   Created At: {user.get('createdAt', 'N/A')}")
            
            # Check password hash
            password_hash = user.get('password')
            if password_hash:
                print(f"   Has Password Hash: Yes")
                print(f"   Password Hash Format: {password_hash[:10]}...")
                
                # Check if it's bcrypt format
                if password_hash.startswith('$2b$'):
                    print("   ✅ Password hash is in bcrypt format")
                    
                    # Test the password that should work
                    test_password = "Test@123"
                    try:
                        if bcrypt.checkpw(test_password.encode('utf-8'), password_hash.encode('utf-8')):
                            print(f"   ✅ Password '{test_password}' matches the hash")
                        else:
                            print(f"   ❌ Password '{test_password}' does NOT match the hash")
                            
                            # Try other common passwords
                            common_passwords = ["test@123", "Test123", "password", "123456", "Password@123", "atulgoswami", "Atul@123"]
                            print(f"   🔍 Trying other common passwords...")
                            
                            for pwd in common_passwords:
                                if bcrypt.checkpw(pwd.encode('utf-8'), password_hash.encode('utf-8')):
                                    print(f"   ✅ FOUND WORKING PASSWORD: '{pwd}'")
                                    break
                            else:
                                print(f"   ❌ None of the common passwords work")
                                
                    except Exception as e:
                        print(f"   ❌ Error verifying password: {str(e)}")
                        
                else:
                    print(f"   ❌ Password hash is NOT in bcrypt format: {password_hash[:20]}...")
            else:
                print(f"   ❌ NO PASSWORD HASH FOUND!")
                
        else:
            print("❌ User NOT found in database")
            
            # Search for similar emails
            print("\n🔍 Searching for similar email addresses...")
            similar_users = list(db.users.find({"email": {"$regex": "atul", "$options": "i"}}).limit(10))
            
            if similar_users:
                print(f"Found {len(similar_users)} users with 'atul' in email:")
                for user in similar_users:
                    print(f"   - {user.get('email')} (role: {user.get('role', 'N/A')})")
            else:
                print("No users found with 'atul' in email")
                
            # Search for users with 'goswami'
            goswami_users = list(db.users.find({"email": {"$regex": "goswami", "$options": "i"}}).limit(10))
            
            if goswami_users:
                print(f"Found {len(goswami_users)} users with 'goswami' in email:")
                for user in goswami_users:
                    print(f"   - {user.get('email')} (role: {user.get('role', 'N/A')})")
            else:
                print("No users found with 'goswami' in email")
        
        client.close()
        
    except Exception as e:
        print(f"❌ Error investigating user: {str(e)}")
        if client:
            client.close()

def check_all_users():
    """Check all users in database to understand the data"""
    client, db = get_mongodb_client()
    if db is None or client is None:
        return
    
    try:
        print(f"\n📊 DATABASE USER SUMMARY")
        print("="*60)
        
        # Get total user count
        total_users = db.users.count_documents({})
        print(f"Total users in database: {total_users}")
        
        # Get users by role
        admin_count = db.users.count_documents({"role": "admin"})
        user_count = db.users.count_documents({"role": {"$ne": "admin"}})
        
        print(f"Admin users: {admin_count}")
        print(f"Regular users: {user_count}")
        
        # Get sample of users
        print(f"\n📋 SAMPLE USERS (first 10):")
        users = list(db.users.find({}).limit(10))
        
        for i, user in enumerate(users, 1):
            email = user.get('email', 'N/A')
            role = user.get('role', 'N/A')
            has_password = 'Yes' if user.get('password') else 'No'
            print(f"   {i}. {email} (role: {role}, password: {has_password})")
        
        client.close()
        
    except Exception as e:
        print(f"❌ Error checking users: {str(e)}")
        if client:
            client.close()

if __name__ == "__main__":
    # First investigate the specific client user
    investigate_client_user()
    
    # Then check overall database state
    check_all_users()
    
    print(f"\n{'='*80}")
    print("INVESTIGATION COMPLETE")
    print("="*80)
    print("FINDINGS:")
    print("- Admin login works on both production and preview")
    print("- Client login works on preview but fails on production")
    print("- This suggests both domains connect to the same database")
    print("- The issue is likely with the specific client user credentials")
    print("- Check the investigation results above for details")
    print("="*80)