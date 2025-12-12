#!/usr/bin/env python3
"""
URGENT: Debug Authentication System Issue

PROBLEM: Admin login works but client login fails. Need to investigate why.

WORKING CREDENTIALS:
- Admin: whitesoilrealty@gmail.com / 5841741123Aa@

FAILING CREDENTIALS:
- Client: avinashgoswami786@gmail.com / 21932194@Av

CONNECTION:
mongodb+srv://whitesoilrealty_db_user:Simple123Password@cluster0.enz1gpp.mongodb.net/estatecoin

TASK:
1. Connect to MongoDB and retrieve BOTH users from the users collection
2. Compare their password hash formats
3. Check if one uses bcrypt and one doesn't
4. Check when each user was created/updated
5. Try to identify why one works and one doesn't

This script will:
- Fetch admin user (whitesoilrealty@gmail.com)
- Fetch client user (avinashgoswami786@gmail.com)
- Compare password hash formats
- Check if hashes start with '$2b$' (bcrypt) or something else
- Report findings
"""

import pymongo
import bcrypt
import json
from datetime import datetime
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv('/app/backend/.env')

# MongoDB connection details
MONGO_URL = os.getenv('MONGO_URL')
DB_NAME = os.getenv('DB_NAME', 'estatecoin')

print("="*80)
print("🔍 AUTHENTICATION SYSTEM INVESTIGATION")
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

def analyze_password_hash(password_hash, user_email):
    """Analyze password hash format and characteristics"""
    if not password_hash:
        return {
            'format': 'MISSING',
            'is_bcrypt': False,
            'length': 0,
            'starts_with': 'N/A',
            'analysis': 'PASSWORD HASH IS NULL/EMPTY - THIS IS THE PROBLEM!'
        }
    
    hash_str = str(password_hash)
    analysis = {
        'format': 'UNKNOWN',
        'is_bcrypt': False,
        'length': len(hash_str),
        'starts_with': hash_str[:10] if len(hash_str) >= 10 else hash_str,
        'analysis': ''
    }
    
    if hash_str.startswith('$2b$'):
        analysis['format'] = 'BCRYPT'
        analysis['is_bcrypt'] = True
        analysis['analysis'] = 'Valid bcrypt hash format'
    elif hash_str.startswith('$2a$'):
        analysis['format'] = 'BCRYPT_OLD'
        analysis['is_bcrypt'] = True
        analysis['analysis'] = 'Older bcrypt hash format (still valid)'
    elif hash_str.startswith('$'):
        analysis['format'] = 'OTHER_HASH'
        analysis['analysis'] = 'Some other hash format (not bcrypt)'
    else:
        analysis['format'] = 'PLAIN_OR_UNKNOWN'
        analysis['analysis'] = 'Possibly plain text or unknown hash format'
    
    return analysis

def test_password_verification(password, password_hash, user_email):
    """Test if password can be verified against the hash"""
    if not password_hash:
        return {
            'can_verify': False,
            'error': 'No password hash to verify against',
            'result': 'FAIL - Missing hash'
        }
    
    try:
        # Try bcrypt verification
        if bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8')):
            return {
                'can_verify': True,
                'error': None,
                'result': 'SUCCESS - Password matches hash'
            }
        else:
            return {
                'can_verify': True,
                'error': None,
                'result': 'FAIL - Password does not match hash'
            }
    except Exception as e:
        return {
            'can_verify': False,
            'error': str(e),
            'result': f'ERROR - {str(e)}'
        }

def investigate_users():
    """Main investigation function"""
    client, db = get_mongodb_client()
    if db is None or client is None:
        print("❌ Cannot proceed without database connection")
        return
    
    try:
        print("\n" + "="*60)
        print("STEP 1: RETRIEVING TARGET USERS")
        print("="*60)
        
        # Target users to investigate
        target_emails = [
            "whitesoilrealty@gmail.com",  # Working admin
            "avinashgoswami786@gmail.com"  # Failing client
        ]
        
        target_passwords = {
            "whitesoilrealty@gmail.com": "5841741123Aa@",
            "avinashgoswami786@gmail.com": "21932194@Av"
        }
        
        users_data = {}
        
        for email in target_emails:
            print(f"\n🔍 Searching for user: {email}")
            user = db.users.find_one({"email": email})
            
            if user:
                print(f"✅ Found user: {email}")
                users_data[email] = {
                    'id': user.get('id'),
                    'email': user.get('email'),
                    'fullName': user.get('fullName', 'Unknown'),
                    'role': user.get('role', 'user'),
                    'password_hash': user.get('password'),
                    'createdAt': user.get('createdAt'),
                    'updatedAt': user.get('updatedAt'),
                    'lastLogin': user.get('lastLogin'),
                    'raw_user': user
                }
            else:
                print(f"❌ User not found: {email}")
                users_data[email] = None
        
        print("\n" + "="*60)
        print("STEP 2: PASSWORD HASH ANALYSIS")
        print("="*60)
        
        for email, user_data in users_data.items():
            if user_data is None:
                print(f"\n❌ SKIPPING {email} - User not found in database")
                continue
            
            print(f"\n📊 ANALYZING USER: {email}")
            print("-" * 50)
            print(f"User ID: {user_data['id']}")
            print(f"Full Name: {user_data['fullName']}")
            print(f"Role: {user_data['role']}")
            print(f"Created At: {user_data['createdAt']}")
            print(f"Updated At: {user_data['updatedAt']}")
            print(f"Last Login: {user_data['lastLogin']}")
            
            # Analyze password hash
            hash_analysis = analyze_password_hash(user_data['password_hash'], email)
            print(f"\n🔐 PASSWORD HASH ANALYSIS:")
            print(f"   Format: {hash_analysis['format']}")
            print(f"   Is bcrypt: {hash_analysis['is_bcrypt']}")
            print(f"   Length: {hash_analysis['length']}")
            print(f"   Starts with: {hash_analysis['starts_with']}")
            print(f"   Analysis: {hash_analysis['analysis']}")
            
            if user_data['password_hash']:
                print(f"   Full hash: {user_data['password_hash']}")
            else:
                print(f"   Full hash: NULL/EMPTY")
            
            # Test password verification
            if email in target_passwords:
                password = target_passwords[email]
                print(f"\n🧪 PASSWORD VERIFICATION TEST:")
                print(f"   Testing password: {password}")
                
                verification_result = test_password_verification(password, user_data['password_hash'], email)
                print(f"   Can verify: {verification_result['can_verify']}")
                print(f"   Result: {verification_result['result']}")
                if verification_result['error']:
                    print(f"   Error: {verification_result['error']}")
        
        print("\n" + "="*60)
        print("STEP 3: COMPARISON AND ROOT CAUSE ANALYSIS")
        print("="*60)
        
        admin_user = users_data.get("whitesoilrealty@gmail.com")
        client_user = users_data.get("avinashgoswami786@gmail.com")
        
        if admin_user and client_user:
            print("\n🔍 COMPARING BOTH USERS:")
            print("-" * 40)
            
            admin_hash = admin_user['password_hash']
            client_hash = client_user['password_hash']
            
            print(f"Admin hash exists: {'YES' if admin_hash else 'NO'}")
            print(f"Client hash exists: {'YES' if client_hash else 'NO'}")
            
            if admin_hash and client_hash:
                admin_analysis = analyze_password_hash(admin_hash, admin_user['email'])
                client_analysis = analyze_password_hash(client_hash, client_user['email'])
                
                print(f"Admin hash format: {admin_analysis['format']}")
                print(f"Client hash format: {client_analysis['format']}")
                
                if admin_analysis['is_bcrypt'] and client_analysis['is_bcrypt']:
                    print("✅ Both users have bcrypt hashes")
                elif admin_analysis['is_bcrypt'] and not client_analysis['is_bcrypt']:
                    print("⚠️  Admin has bcrypt, client does not")
                elif not admin_analysis['is_bcrypt'] and client_analysis['is_bcrypt']:
                    print("⚠️  Client has bcrypt, admin does not")
                else:
                    print("❌ Neither user has bcrypt hashes")
            
            elif admin_hash and not client_hash:
                print("🚨 ROOT CAUSE IDENTIFIED: Client user has NO password hash!")
                print("   This explains why client login fails - there's no password to verify against.")
            
            elif not admin_hash and client_hash:
                print("🚨 UNEXPECTED: Admin has no hash but client does")
            
            else:
                print("🚨 CRITICAL: Both users have no password hashes!")
        
        elif admin_user and not client_user:
            print("❌ Client user not found in database")
        
        elif not admin_user and client_user:
            print("❌ Admin user not found in database")
        
        else:
            print("❌ Neither user found in database")
        
        print("\n" + "="*60)
        print("STEP 4: ADDITIONAL DATABASE INVESTIGATION")
        print("="*60)
        
        # Check total users count
        total_users = db.users.count_documents({})
        print(f"Total users in database: {total_users}")
        
        # Check users with missing password hashes
        users_without_passwords = db.users.count_documents({"password": {"$in": [None, ""]}})
        print(f"Users without password hashes: {users_without_passwords}")
        
        # Check users with bcrypt hashes
        users_with_bcrypt = db.users.count_documents({"password": {"$regex": "^\\$2[ab]\\$"}})
        print(f"Users with bcrypt hashes: {users_with_bcrypt}")
        
        # Sample a few users to see the pattern
        print(f"\n📋 SAMPLE OF OTHER USERS:")
        sample_users = list(db.users.find({}).limit(5))
        for i, user in enumerate(sample_users, 1):
            email = user.get('email', 'Unknown')
            has_password = bool(user.get('password'))
            role = user.get('role', 'user')
            print(f"   {i}. {email} (role: {role}, has_password: {has_password})")
        
        print("\n" + "="*60)
        print("INVESTIGATION SUMMARY")
        print("="*60)
        
        if admin_user and client_user:
            admin_has_hash = bool(admin_user['password_hash'])
            client_has_hash = bool(client_user['password_hash'])
            
            if admin_has_hash and not client_has_hash:
                print("🎯 ROOT CAUSE CONFIRMED:")
                print("   ✅ Admin user has valid password hash")
                print("   ❌ Client user has NO password hash (NULL/empty)")
                print("   📝 SOLUTION: Client user needs password reset or admin needs to set password")
                print("\n💡 RECOMMENDED ACTIONS:")
                print("   1. Use password reset functionality for client user")
                print("   2. Or admin can manually set password hash in database")
                print("   3. Verify password hashing is working during user registration")
            
            elif admin_has_hash and client_has_hash:
                print("🤔 BOTH USERS HAVE PASSWORD HASHES:")
                print("   Need to test actual login API to see why client fails")
                print("   Possible issues: password encoding, hash format, API logic")
            
            else:
                print("🚨 UNEXPECTED SCENARIO:")
                print(f"   Admin has hash: {admin_has_hash}")
                print(f"   Client has hash: {client_has_hash}")
        
        client.close()
        
    except Exception as e:
        print(f"❌ Investigation error: {str(e)}")
        if client:
            client.close()

if __name__ == "__main__":
    investigate_users()