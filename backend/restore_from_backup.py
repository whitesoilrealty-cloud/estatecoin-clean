"""
Emergency restore script to restore all users from the latest backup
"""
import asyncio
import json
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

async def restore_users():
    """Restore users from the latest backup"""
    mongo_url = os.environ.get('MONGO_URL')
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get('DB_NAME', 'test_database')]
    
    # Find the latest user backup
    backup_files = sorted([f for f in os.listdir('/app/backend/backups/') if f.startswith('users_')])
    if not backup_files:
        print("❌ No user backups found!")
        return
    
    latest_backup = f'/app/backend/backups/{backup_files[-1]}'
    print(f"📂 Restoring from: {latest_backup}")
    
    # Load backup data
    with open(latest_backup, 'r') as f:
        users_data = json.load(f)
    
    print(f"📊 Found {len(users_data)} users in backup")
    
    # Check current user count
    current_count = await db.users.count_documents({})
    print(f"📊 Current users in database: {current_count}")
    
    if current_count > 0:
        response = input(f"⚠️  Database already has {current_count} users. Clear and restore? (yes/no): ")
        if response.lower() != 'yes':
            print("❌ Restoration cancelled")
            return
        
        # Clear existing users
        await db.users.delete_many({})
        print("✅ Cleared existing users")
    
    # Restore users
    if users_data:
        # Convert string dates to datetime objects if needed
        for user in users_data:
            if 'createdAt' in user and isinstance(user['createdAt'], str):
                user['createdAt'] = datetime.fromisoformat(user['createdAt'])
            if 'updatedAt' in user and isinstance(user['updatedAt'], str):
                user['updatedAt'] = datetime.fromisoformat(user['updatedAt'])
        
        result = await db.users.insert_many(users_data)
        print(f"✅ Restored {len(result.inserted_ids)} users")
        
        # Verify restoration
        restored_count = await db.users.count_documents({})
        print(f"✅ Final user count: {restored_count}")
        
        # Check for specific user
        user = await db.users.find_one({'email': 'avinashgoswami786@gmail.com'})
        if user:
            print(f"\n✅ User 'avinashgoswami786@gmail.com' successfully restored!")
            print(f"   Balance: ₹{user.get('balance')}")
        else:
            print(f"\n❌ User 'avinashgoswami786@gmail.com' NOT found after restoration")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(restore_users())
