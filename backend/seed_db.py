import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os
from pathlib import Path
from datetime import datetime, timedelta

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Sample properties data
properties_data = [
    {
        "id": "1",
        "name": "Luxury Apartment Complex - Manhattan",
        "location": "New York, NY",
        "type": "Residential",
        "image": "https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=800",
        "totalValue": 5000000,
        "tokenPrice": 100,
        "totalTokens": 50000,
        "availableTokens": 12500,
        "annualReturn": 8.5,
        "status": "active",
        "details": {
            "address": "123 Park Avenue, Manhattan, NY 10016",
            "yearBuilt": 2020,
            "units": 45,
            "occupancy": 95,
            "rentalIncome": 425000,
            "description": "Premium luxury apartment complex in the heart of Manhattan with high occupancy rates and stable rental income."
        },
        "documents": [
            {"name": "Property Valuation Report", "type": "PDF", "verified": True},
            {"name": "Legal Documentation", "type": "PDF", "verified": True},
            {"name": "SPV Formation Documents", "type": "PDF", "verified": True}
        ],
        "createdAt": datetime.utcnow(),
        "updatedAt": datetime.utcnow()
    },
    {
        "id": "2",
        "name": "Commercial Plaza - Downtown",
        "location": "Los Angeles, CA",
        "type": "Commercial",
        "image": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=800",
        "totalValue": 8500000,
        "tokenPrice": 250,
        "totalTokens": 34000,
        "availableTokens": 8500,
        "annualReturn": 9.2,
        "status": "active",
        "details": {
            "address": "456 Commercial Blvd, Los Angeles, CA 90012",
            "yearBuilt": 2018,
            "units": 12,
            "occupancy": 100,
            "rentalIncome": 782000,
            "description": "Prime commercial property with long-term enterprise tenants and excellent growth potential."
        },
        "documents": [
            {"name": "Property Valuation Report", "type": "PDF", "verified": True},
            {"name": "Legal Documentation", "type": "PDF", "verified": True},
            {"name": "SPV Formation Documents", "type": "PDF", "verified": True}
        ],
        "createdAt": datetime.utcnow(),
        "updatedAt": datetime.utcnow()
    },
    {
        "id": "3",
        "name": "Beachfront Resort Hotel",
        "location": "Miami, FL",
        "type": "Hospitality",
        "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=800",
        "totalValue": 12000000,
        "tokenPrice": 500,
        "totalTokens": 24000,
        "availableTokens": 0,
        "annualReturn": 10.5,
        "status": "funded",
        "details": {
            "address": "789 Ocean Drive, Miami Beach, FL 33139",
            "yearBuilt": 2019,
            "units": 120,
            "occupancy": 88,
            "rentalIncome": 1260000,
            "description": "Luxurious beachfront resort hotel with premium amenities and high seasonal demand."
        },
        "documents": [
            {"name": "Property Valuation Report", "type": "PDF", "verified": True},
            {"name": "Legal Documentation", "type": "PDF", "verified": True},
            {"name": "SPV Formation Documents", "type": "PDF", "verified": True}
        ],
        "createdAt": datetime.utcnow(),
        "updatedAt": datetime.utcnow()
    },
    {
        "id": "4",
        "name": "Tech Office Space",
        "location": "Austin, TX",
        "type": "Commercial",
        "image": "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800",
        "totalValue": 6200000,
        "tokenPrice": 150,
        "totalTokens": 41333,
        "availableTokens": 20666,
        "annualReturn": 7.8,
        "status": "active",
        "details": {
            "address": "321 Innovation Way, Austin, TX 78701",
            "yearBuilt": 2021,
            "units": 8,
            "occupancy": 92,
            "rentalIncome": 483600,
            "description": "Modern office space designed for tech companies with flexible layouts and smart building features."
        },
        "documents": [
            {"name": "Property Valuation Report", "type": "PDF", "verified": True},
            {"name": "Legal Documentation", "type": "PDF", "verified": True},
            {"name": "SPV Formation Documents", "type": "PDF", "verified": True}
        ],
        "createdAt": datetime.utcnow(),
        "updatedAt": datetime.utcnow()
    }
]

# Sample user ID for demo
user_id = "demo-user-123"

# Sample investments
investments_data = [
    {
        "id": "inv-1",
        "userId": user_id,
        "propertyId": "1",
        "tokensOwned": 250,
        "investmentValue": 25000,
        "purchaseDate": datetime.utcnow() - timedelta(days=230),
        "createdAt": datetime.utcnow() - timedelta(days=230),
        "updatedAt": datetime.utcnow() - timedelta(days=230)
    },
    {
        "id": "inv-2",
        "userId": user_id,
        "propertyId": "3",
        "tokensOwned": 50,
        "investmentValue": 25000,
        "purchaseDate": datetime.utcnow() - timedelta(days=195),
        "createdAt": datetime.utcnow() - timedelta(days=195),
        "updatedAt": datetime.utcnow() - timedelta(days=195)
    }
]

# Sample revenue distributions
revenue_distributions_data = [
    {
        "id": "rd-1",
        "userId": user_id,
        "propertyId": "1",
        "propertyName": "Luxury Apartment Complex",
        "amount": 625,
        "date": datetime.utcnow() - timedelta(days=7),
        "status": "completed",
        "type": "Rental Income",
        "createdAt": datetime.utcnow() - timedelta(days=7),
        "updatedAt": datetime.utcnow() - timedelta(days=7)
    },
    {
        "id": "rd-2",
        "userId": user_id,
        "propertyId": "3",
        "propertyName": "Beachfront Resort Hotel",
        "amount": 875,
        "date": datetime.utcnow() - timedelta(days=7),
        "status": "completed",
        "type": "Rental Income",
        "createdAt": datetime.utcnow() - timedelta(days=7),
        "updatedAt": datetime.utcnow() - timedelta(days=7)
    },
    {
        "id": "rd-3",
        "userId": user_id,
        "propertyId": "1",
        "propertyName": "Luxury Apartment Complex",
        "amount": 625,
        "date": datetime.utcnow() - timedelta(days=37),
        "status": "completed",
        "type": "Rental Income",
        "createdAt": datetime.utcnow() - timedelta(days=37),
        "updatedAt": datetime.utcnow() - timedelta(days=37)
    }
]

async def seed_database():
    print("Seeding database...")
    
    # Clear existing data
    await db.properties.delete_many({})
    await db.investments.delete_many({})
    await db.revenue_distributions.delete_many({})
    print("✓ Cleared existing data")
    
    # Insert properties
    await db.properties.insert_many(properties_data)
    print(f"✓ Inserted {len(properties_data)} properties")
    
    # Insert investments
    await db.investments.insert_many(investments_data)
    print(f"✓ Inserted {len(investments_data)} investments")
    
    # Insert revenue distributions
    await db.revenue_distributions.insert_many(revenue_distributions_data)
    print(f"✓ Inserted {len(revenue_distributions_data)} revenue distributions")
    
    print("\n✅ Database seeded successfully!")
    print(f"Demo user ID: {user_id}")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_database())
