"""
Property Data Recovery Script - Restores Properties with Token Data
This script creates default properties if the database is empty
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
import uuid
import os
from dotenv import load_dotenv

load_dotenv()

# MongoDB connection from environment
MONGO_URL = os.environ.get('MONGO_URL')
client = AsyncIOMotorClient(MONGO_URL)
db = client[os.environ.get('DB_NAME', 'test_database')]

async def restore_default_properties():
    """Restore default properties with proper token allocation"""
    
    # Check if properties already exist
    existing_count = await db.properties.count_documents({})
    
    if existing_count > 0:
        print(f"⚠️  Database already has {existing_count} properties.")
        response = input("Do you want to restore anyway? This will add more properties. (yes/no): ")
        if response.lower() != 'yes':
            print("Restoration cancelled.")
            return
    
    # Default properties with proper token setup
    default_properties = [
        {
            "id": str(uuid.uuid4()),
            "name": "Tech Park - Phase 2 Development",
            "location": "Bangalore, Karnataka",
            "type": "Commercial",
            "category": "Under-Construction Commercial",
            "image": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=800",
            "totalValue": 100000000,  # 10 Cr
            "tokenPrice": 1000,
            "totalTokens": 100000,
            "availableTokens": 100000,
            "soldTokens": 0,
            "annualReturn": 22.5,
            "rentalYield": 5.5,
            "occupancy": 100,
            "expectedGrowth": 22.5,
            "nav": 100000000,
            "status": "active",
            "details": {
                "address": "Tech Park Road",
                "city": "Bangalore",
                "state": "Karnataka",
                "zipCode": "560001",
                "builtYear": 2025,
                "propertySize": "50000 sq ft",
                "occupancyRate": 100,
                "description": "Premium tech park development in Bangalore's IT hub",
                "rentalIncome": 5500000
            },
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Underconstruction Residential",
            "location": "Mumbai",
            "type": "Residential",
            "category": "Under-Construction Residential",
            "image": "https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=800",
            "totalValue": 72000000,  # 7.2 Cr
            "tokenPrice": 720,
            "totalTokens": 100000,
            "availableTokens": 100000,
            "soldTokens": 0,
            "annualReturn": 22.5,
            "rentalYield": 4.5,
            "occupancy": 95,
            "expectedGrowth": 22.5,
            "nav": 72000000,
            "status": "active",
            "details": {
                "address": "Marine Drive Extension",
                "city": "Mumbai",
                "state": "Maharashtra",
                "zipCode": "400001",
                "builtYear": 2025,
                "propertySize": "30000 sq ft",
                "occupancyRate": 95,
                "description": "Luxury residential project near Mumbai's waterfront",
                "rentalIncome": 3240000
            },
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        }
    ]
    
    print(f"\n🔄 Restoring {len(default_properties)} properties with token data...")
    
    for prop in default_properties:
        try:
            # Insert the property
            await db.properties.insert_one(prop)
            print(f"✅ Restored: {prop['name']}")
            print(f"   - Total Tokens: {prop['totalTokens']}")
            print(f"   - Available Tokens: {prop['availableTokens']}")
            print(f"   - Token Price: ₹{prop['tokenPrice']}")
            print(f"   - Property ID: {prop['id']}")
        except Exception as e:
            print(f"❌ Failed to restore {prop['name']}: {str(e)}")
    
    # Verify restoration
    final_count = await db.properties.count_documents({})
    print(f"\n✅ Restoration complete! Total properties in database: {final_count}")
    
    # Show token allocation summary
    print("\n📊 Token Allocation Summary:")
    properties = await db.properties.find({}, {
        "name": 1, 
        "totalTokens": 1, 
        "availableTokens": 1, 
        "soldTokens": 1,
        "tokenPrice": 1
    }).to_list(100)
    
    for prop in properties:
        print(f"\n{prop['name']}:")
        print(f"  Total Tokens: {prop.get('totalTokens', 'N/A')}")
        print(f"  Available: {prop.get('availableTokens', 'N/A')}")
        print(f"  Sold: {prop.get('soldTokens', 'N/A')}")
        print(f"  Price per Token: ₹{prop.get('tokenPrice', 'N/A')}")

async def check_token_integrity():
    """Check token data integrity across all properties"""
    print("\n🔍 Checking token data integrity...")
    
    properties = await db.properties.find({}).to_list(1000)
    
    issues = []
    for prop in properties:
        prop_id = prop.get('id', 'unknown')
        name = prop.get('name', 'Unknown')
        
        total = prop.get('totalTokens', 0)
        available = prop.get('availableTokens', 0)
        sold = prop.get('soldTokens', 0)
        
        if total == 0 or total is None:
            issues.append(f"⚠️  {name}: totalTokens is missing or zero")
        
        if available is None:
            issues.append(f"⚠️  {name}: availableTokens is missing")
        
        if sold is None:
            issues.append(f"⚠️  {name}: soldTokens is missing")
        
        if total > 0 and available + sold != total:
            issues.append(f"⚠️  {name}: Token math doesn't add up (total: {total}, available: {available}, sold: {sold})")
    
    if issues:
        print("\n⚠️  Token integrity issues found:")
        for issue in issues:
            print(f"  {issue}")
    else:
        print("✅ All properties have valid token data!")

async def main():
    """Main execution"""
    print("=" * 60)
    print("Property Data Recovery & Token Restoration Script")
    print("=" * 60)
    
    # Check current state
    count = await db.properties.count_documents({})
    print(f"\nCurrent properties in database: {count}")
    
    if count == 0:
        print("\n⚠️  Database is empty! Restoring default properties...")
        await restore_default_properties()
    else:
        print("\nChecking existing properties for token integrity issues...")
        await check_token_integrity()
        
        response = input("\nDo you want to add default properties anyway? (yes/no): ")
        if response.lower() == 'yes':
            await restore_default_properties()
    
    await check_token_integrity()
    
    print("\n" + "=" * 60)
    print("Script execution complete!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
