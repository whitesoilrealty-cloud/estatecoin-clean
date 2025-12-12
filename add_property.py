#!/usr/bin/env python3
"""
Quick Property Add Script
Run this to add a new property without editing seed_db.py
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os
from pathlib import Path
from datetime import datetime

# Load environment
ROOT_DIR = Path(__file__).parent / 'backend'
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

async def add_property():
    print("=" * 60)
    print("ADD NEW PROPERTY TO ESTATECOIN")
    print("=" * 60)
    
    # Get property details
    name = input("\nProperty Name: ")
    location = input("Location (e.g., Mumbai, India): ")
    
    print("\nProperty Type:")
    print("1. Residential")
    print("2. Commercial")
    print("3. Hospitality")
    type_choice = input("Choose (1-3): ")
    prop_type = ["Residential", "Commercial", "Hospitality"][int(type_choice) - 1]
    
    image = input("\nImage URL (from Unsplash/Pexels): ")
    total_value = float(input("Total Property Value (₹): "))
    token_price = float(input("Price per Token (₹): "))
    total_tokens = int(total_value / token_price)
    annual_return = float(input("Expected Annual Return (%): "))
    
    print("\n--- Property Details ---")
    address = input("Full Address: ")
    year_built = int(input("Year Built: "))
    units = int(input("Number of Units: "))
    occupancy = int(input("Occupancy Rate (%): "))
    rental_income = float(input("Annual Rental Income (₹): "))
    description = input("Property Description: ")
    
    # Create property object
    property_data = {
        "id": str(len(await db.properties.find().to_list(1000)) + 1),
        "name": name,
        "location": location,
        "type": prop_type,
        "image": image,
        "totalValue": total_value,
        "tokenPrice": token_price,
        "totalTokens": total_tokens,
        "availableTokens": total_tokens,
        "annualReturn": annual_return,
        "status": "active",
        "details": {
            "address": address,
            "yearBuilt": year_built,
            "units": units,
            "occupancy": occupancy,
            "rentalIncome": rental_income,
            "description": description
        },
        "documents": [
            {"name": "Property Valuation Report", "type": "PDF", "verified": True},
            {"name": "Legal Documentation", "type": "PDF", "verified": True},
            {"name": "SPV Formation Documents", "type": "PDF", "verified": True}
        ],
        "createdAt": datetime.utcnow(),
        "updatedAt": datetime.utcnow()
    }
    
    # Insert into database
    await db.properties.insert_one(property_data)
    
    print("\n" + "=" * 60)
    print("✅ PROPERTY ADDED SUCCESSFULLY!")
    print("=" * 60)
    print(f"Property Name: {name}")
    print(f"Total Value: ₹{total_value:,.0f}")
    print(f"Token Price: ₹{token_price}")
    print(f"Total Tokens: {total_tokens:,}")
    print(f"Annual Return: {annual_return}%")
    print("\nProperty is now live on the platform!")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(add_property())
