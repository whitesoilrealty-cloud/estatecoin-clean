"""Migration Script: Merge Duplicate Holdings
Run this ONCE after deploying the holdings merge fixes
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path
from datetime import datetime, timezone

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

async def merge_duplicate_holdings():
    """
    Merge all duplicate holdings for the same userId + propertyId combination
    """
    mongo_url = os.environ['MONGO_URL']
    db_name = os.environ.get('DB_NAME', 'estatecoin')
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    print("=" * 70)
    print("🔄 HOLDINGS DEDUPLICATION MIGRATION")
    print("=" * 70)
    print(f"Database: {db_name}")
    
    # Find all unique userId + propertyId combinations
    pipeline = [
        {
            "$group": {
                "_id": {
                    "user_id": "$user_id",
                    "property_id": "$property_id"
                },
                "count": {"$sum": 1},
                "docs": {"$push": "$$ROOT"}
            }
        },
        {
            "$match": {
                "count": {"$gt": 1}  # Only groups with duplicates
            }
        }
    ]
    
    duplicates = await db.user_tokens.aggregate(pipeline).to_list(None)
    
    print(f"Found {len(duplicates)} user-property combinations with duplicates")
    print()
    
    merged_count = 0
    deleted_count = 0
    
    for group in duplicates:
        user_id = group['_id']['user_id']
        property_id = group['_id']['property_id']
        docs = group['docs']
        
        print(f"Merging holdings for user_id={user_id}, property_id={property_id}")
        print(f"  Found {len(docs)} duplicate entries")
        
        # Calculate totals
        total_quantity = sum(doc.get('quantity', 0) for doc in docs)
        total_investment = sum(doc.get('total_investment', 0) for doc in docs)
        
        # Calculate weighted average buy price
        if total_quantity > 0:
            avg_buy_price = total_investment / total_quantity
        else:
            avg_buy_price = docs[0].get('buy_price', 0)
        
        # Keep the oldest document (first created)
        docs_sorted = sorted(docs, key=lambda x: x.get('created_at', datetime.min))
        keep_doc = docs_sorted[0]
        delete_docs = docs_sorted[1:]
        
        print(f"  Total quantity: {total_quantity}")
        print(f"  Total investment: {total_investment}")
        print(f"  Average buy price: {avg_buy_price}")
        print(f"  Keeping document: {keep_doc['id']}")
        print(f"  Deleting {len(delete_docs)} duplicate(s)")
        
        # Update the kept document with merged values
        await db.user_tokens.update_one(
            {"_id": keep_doc["_id"]},
            {
                "$set": {
                    "quantity": total_quantity,
                    "total_investment": total_investment,
                    "buy_price": avg_buy_price,
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )
        
        # Delete all duplicate documents
        for doc in delete_docs:
            await db.user_tokens.delete_one({"_id": doc["_id"]})
            deleted_count += 1
        
        merged_count += 1
        print(f"  ✅ Merged successfully")
        print()
    
    print("=" * 70)
    print(f"✅ MIGRATION COMPLETE")
    print(f"   Merged: {merged_count} user-property combinations")
    print(f"   Deleted: {deleted_count} duplicate documents")
    print("=" * 70)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(merge_duplicate_holdings())
