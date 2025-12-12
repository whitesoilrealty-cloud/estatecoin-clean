#!/usr/bin/env python3
"""
Complete Property Restoration - All 4 Properties
Restores all properties that were deleted during admin panel edits
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from datetime import datetime, timezone

async def restore_all_properties():
    load_dotenv()
    mongo_url = os.environ.get('MONGO_URL')
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ.get('DB_NAME', 'test_database')]
    
    print("=" * 80)
    print("RESTORING ALL 4 PROPERTIES")
    print("=" * 80)
    
    # First, clear existing properties to avoid duplicates
    print("\nClearing existing properties...")
    result = await db.properties.delete_many({})
    print(f"Deleted {result.deleted_count} existing properties")
    
    # Define all 4 properties with correct data
    properties = [
        {
            "id": "pre-leased-commercial-1",
            "name": "Premium Office Complex - BKC",
            "location": "Mumbai, Maharashtra",
            "type": "Commercial",
            "category": "Pre-Leased Commercial",
            "image": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=800",
            "totalValue": 150000000,
            "tokenPrice": 1500,
            "totalTokens": 100000,
            "availableTokens": 100000,
            "soldTokens": 0,
            "annualReturn": 10.0,
            "rentalYield": 5.5,
            "occupancy": 100,
            "nav": 150000000,
            "status": "active",
            "details": {
                "address": "Bandra Kurla Complex, Mumbai",
                "city": "Mumbai",
                "state": "Maharashtra",
                "zipCode": "400051",
                "builtYear": 2021,
                "propertySize": "15000 sqft",
                "occupancyRate": 100.0,
                "description": "Premium office space in BKC with long-term leases to MNC tenants."
            },
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": "pre-leased-residential-1",
            "name": "Luxury Apartments - Bandra West",
            "location": "Mumbai, Maharashtra",
            "type": "Residential",
            "category": "Pre-Leased Residential",
            "image": "https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=800",
            "totalValue": 50000000,
            "tokenPrice": 500,
            "totalTokens": 100000,
            "availableTokens": 100000,
            "soldTokens": 0,
            "annualReturn": 8.0,
            "rentalYield": 4.0,
            "occupancy": 95,
            "nav": 50000000,
            "status": "active",
            "details": {
                "address": "Bandra West, Mumbai",
                "city": "Mumbai",
                "state": "Maharashtra",
                "zipCode": "400050",
                "builtYear": 2020,
                "propertySize": "3500 sqft",
                "occupancyRate": 95.0,
                "description": "Premium luxury apartments in the heart of Bandra West with excellent rental returns."
            },
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": "under-construction-commercial-1",
            "name": "Tech Park - Phase 2 Development",
            "location": "Bangalore, Karnataka",
            "type": "Commercial",
            "category": "Under-Construction Commercial",
            "image": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=800",
            "totalValue": 100000000,
            "tokenPrice": 1000,
            "totalTokens": 100000,
            "availableTokens": 100000,
            "soldTokens": 0,
            "annualReturn": 12.0,
            "rentalYield": 5.5,
            "occupancy": 0,
            "expectedGrowth": 15.0,
            "nav": 100000000,
            "status": "active",
            "details": {
                "address": "Electronic City, Bangalore",
                "city": "Bangalore",
                "state": "Karnataka",
                "zipCode": "560100",
                "builtYear": 2026,
                "propertySize": "10000 sqft",
                "occupancyRate": 0.0,
                "description": "State-of-the-art tech park under construction with pre-leasing commitments from major IT companies."
            },
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": "under-construction-residential-1",
            "name": "Underconstruction Residential",
            "location": "Mumbai",
            "type": "Residential",
            "category": "Under-Construction Residential",
            "image": "https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=800",
            "totalValue": 72000000,
            "tokenPrice": 720,
            "totalTokens": 100000,
            "availableTokens": 100000,
            "soldTokens": 0,
            "annualReturn": 10.0,
            "rentalYield": 4.0,
            "occupancy": 0,
            "expectedGrowth": 12.0,
            "nav": 72000000,
            "status": "active",
            "details": {
                "address": "Mumbai Suburbs",
                "city": "Mumbai",
                "state": "Maharashtra",
                "zipCode": "400001",
                "builtYear": 2026,
                "propertySize": "5000 sqft",
                "occupancyRate": 0.0,
                "description": "Modern residential complex under construction in prime Mumbai location."
            },
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        }
    ]
    
    # Insert all properties
    print("\nRestoring all 4 properties...")
    await db.properties.insert_many(properties)
    
    # Verify
    print("\n" + "=" * 80)
    print("RESTORATION COMPLETE - ALL 4 PROPERTIES:")
    print("=" * 80)
    
    all_props = await db.properties.find().sort("category", 1).to_list(length=100)
    for idx, prop in enumerate(all_props, 1):
        print(f"\n{idx}. {prop.get('name')}")
        print(f"   Category: {prop.get('category')}")
        print(f"   Location: {prop.get('location')}")
        print(f"   Token Price: ₹{prop.get('tokenPrice')}")
        print(f"   Total Tokens: {prop.get('totalTokens'):,}")
        print(f"   Available: {prop.get('availableTokens'):,}")
        print(f"   Sold: {prop.get('soldTokens')}")
    
    print("\n" + "=" * 80)
    print("✅ ALL 4 PROPERTIES RESTORED SUCCESSFULLY!")
    print("=" * 80)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(restore_all_properties())
