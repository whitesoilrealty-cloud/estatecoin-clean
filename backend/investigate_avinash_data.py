import os
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import json

load_dotenv()

async def investigate():
    mongo_url = os.getenv('MONGO_URL')
    db_name = os.getenv('DB_NAME', 'estatecoin')
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print(f"Using database: {db_name}")
    
    # Search for the user
    print("=" * 60)
    print("SEARCHING FOR avinashgoswami786@gmail.com")
    print("=" * 60)
    
    user = await db.users.find_one({"email": "avinashgoswami786@gmail.com"})
    if user:
        print("\n✓ USER FOUND:")
        print(json.dumps({
            "id": user.get("id"),
            "email": user.get("email"),
            "name": user.get("name"),
            "balance": user.get("balance"),
            "totalDeposited": user.get("totalDeposited"),
            "totalWithdrawn": user.get("totalWithdrawn")
        }, indent=2))
    else:
        print("\n✗ USER NOT FOUND IN DATABASE")
        
    # Check withdrawal requests
    print("\n" + "=" * 60)
    print("WITHDRAWAL REQUESTS FOR THIS USER:")
    print("=" * 60)
    
    withdrawals = await db.withdrawal_requests.find({"email": "avinashgoswami786@gmail.com"}).to_list(length=None)
    if withdrawals:
        print(f"\n✓ Found {len(withdrawals)} withdrawal requests:")
        for w in withdrawals:
            print(json.dumps({
                "id": w.get("id"),
                "amount": w.get("amount"),
                "status": w.get("status"),
                "createdAt": w.get("createdAt"),
                "processedAt": w.get("processedAt")
            }, indent=2))
    else:
        print("\n✗ NO WITHDRAWAL REQUESTS FOUND")
        
    # Check transactions
    print("\n" + "=" * 60)
    print("TRANSACTIONS FOR THIS USER:")
    print("=" * 60)
    
    transactions = await db.transactions.find({"email": "avinashgoswami786@gmail.com"}).to_list(length=None)
    if transactions:
        print(f"\n✓ Found {len(transactions)} transactions:")
        for t in transactions:
            print(json.dumps({
                "id": t.get("id"),
                "type": t.get("type"),
                "amount": t.get("amount"),
                "status": t.get("status"),
                "createdAt": t.get("createdAt")
            }, indent=2))
    else:
        print("\n✗ NO TRANSACTIONS FOUND")
        
    # Count total documents in each collection
    print("\n" + "=" * 60)
    print("DATABASE STATISTICS:")
    print("=" * 60)
    
    users_count = await db.users.count_documents({})
    withdrawals_count = await db.withdrawal_requests.count_documents({})
    transactions_count = await db.transactions.count_documents({})
    
    print(f"\nTotal users: {users_count}")
    print(f"Total withdrawal requests: {withdrawals_count}")
    print(f"Total transactions: {transactions_count}")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(investigate())
