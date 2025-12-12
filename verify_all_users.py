import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv("/app/backend/.env")

async def verify_all_users():
    mongo_url = os.environ.get('MONGO_URL')
    db_name = os.environ.get('DB_NAME', 'estatecoin')
    
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("🔍 Checking all user accounts for valid password hashes...\n")
    
    users = await db.users.find({}).to_list(length=None)
    
    total_users = len(users)
    admin_count = 0
    client_count = 0
    missing_hash = []
    invalid_hash = []
    
    for user in users:
        email = user.get('email', 'N/A')
        role = user.get('role', 'N/A')
        hashed_password = user.get('hashedPassword')
        
        if role == 'admin':
            admin_count += 1
        else:
            client_count += 1
        
        # Check if password hash exists
        if not hashed_password:
            missing_hash.append(email)
            print(f"❌ {email} ({role}): NO PASSWORD HASH")
        # Check if it looks like a valid bcrypt hash
        elif not hashed_password.startswith('$2b$'):
            invalid_hash.append(email)
            print(f"⚠️  {email} ({role}): INVALID HASH FORMAT")
        else:
            print(f"✅ {email} ({role}): Valid hash")
    
    print(f"\n📊 Summary:")
    print(f"Total users: {total_users}")
    print(f"Admin accounts: {admin_count}")
    print(f"Client accounts: {client_count}")
    print(f"Missing password hash: {len(missing_hash)}")
    print(f"Invalid password hash: {len(invalid_hash)}")
    
    if missing_hash:
        print(f"\n❌ Accounts with missing hash: {', '.join(missing_hash)}")
    if invalid_hash:
        print(f"\n⚠️  Accounts with invalid hash: {', '.join(invalid_hash)}")
    
    if not missing_hash and not invalid_hash:
        print("\n✅ ALL USER ACCOUNTS HAVE VALID PASSWORD HASHES!")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(verify_all_users())
