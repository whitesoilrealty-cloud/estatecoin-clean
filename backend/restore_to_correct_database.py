"""
Restore data to the CORRECT database (test_database as per .env)
"""

import os
import asyncio
import json
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from datetime import datetime
from passlib.context import CryptContext

load_dotenv()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def restore_all():
    backup_dir = "/app/backend/secure_backups/full_backup_20251109_090336"
    
    # Get the correct database name from environment
    db_name = os.getenv('DB_NAME', 'test_database')
    
    print("=" * 80)
    print(f"RESTORING DATA TO CORRECT DATABASE: {db_name}")
    print("=" * 80)
    print(f"Backup source: {backup_dir}")
    print("=" * 80)
    
    mongo_url = os.getenv('MONGO_URL')
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    collections = [
        'users',
        'properties',
        'investments',
        'orders',
        'trades',
        'transactions',
        'deposit_requests',
        'withdrawal_requests',
        'user_tokens'
    ]
    
    total_restored = 0
    
    for collection_name in collections:
        backup_file = os.path.join(backup_dir, f"{collection_name}.json")
        
        if not os.path.exists(backup_file):
            print(f"\n⚠️  {collection_name}: backup file not found")
            continue
        
        with open(backup_file, 'r') as f:
            data = json.load(f)
        
        if not data:
            print(f"\n⚠️  {collection_name}: no data")
            continue
        
        current_count = await db[collection_name].count_documents({})
        
        print(f"\n{collection_name}:")
        print(f"  Current: {current_count} | Backup: {len(data)}")
        
        # Clear existing
        if current_count > 0:
            await db[collection_name].delete_many({})
            print(f"  Cleared {current_count} documents")
        
        # Remove _id
        for doc in data:
            if '_id' in doc:
                del doc['_id']
        
        # Insert
        try:
            result = await db[collection_name].insert_many(data)
            restored_count = len(result.inserted_ids)
            total_restored += restored_count
            print(f"  ✅ Restored {restored_count} documents")
        except Exception as e:
            print(f"  ❌ Error: {str(e)}")
    
    print("\n" + "=" * 80)
    print(f"✅ DATA RESTORATION COMPLETE")
    print(f"Total documents restored: {total_restored}")
    print("=" * 80)
    
    # Now update passwords for critical users
    print("\n" + "=" * 80)
    print("RESETTING PASSWORDS FOR RESTORED USERS")
    print("=" * 80)
    
    users_to_reset = [
        {'email': 'avinashgoswami786@gmail.com', 'password': 'TempPass@123'},
        {'email': 'nehagoswami0303@gmail.com', 'password': 'Neha@1631'},
        {'email': 'whitesoilrealty@gmail.com', 'password': 'WhiteSoil@123'}
    ]
    
    for user_info in users_to_reset:
        email = user_info['email']
        password = user_info['password']
        
        user = await db.users.find_one({'email': email})
        if user:
            hashed = pwd_context.hash(password)
            await db.users.update_one(
                {'email': email},
                {'$set': {'hashedPassword': hashed}}
            )
            print(f"✅ {email} - password reset")
        else:
            print(f"⚠️  {email} - not found")
    
    print("\n" + "=" * 80)
    print("ALL DONE!")
    print("=" * 80)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(restore_all())
