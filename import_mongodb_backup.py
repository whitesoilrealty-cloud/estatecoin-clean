"""
MongoDB Data Import Script
===========================
This script imports the backup data from mongodb_backup.json into a MongoDB database.

USAGE:
    python import_mongodb_backup.py

REQUIREMENTS:
    1. Update MONGO_URL in backend/.env with your new MongoDB Atlas connection string
    2. Ensure backend/.env file is properly configured
    3. Run from /app directory

The script will:
- Read mongodb_backup.json
- Connect to the MongoDB instance specified in backend/.env
- Import all collections and documents
- Preserve all data types and relationships
"""

import asyncio
import json
import os
import sys
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
from bson import ObjectId

def parse_mongo_types(obj):
    """Convert JSON representations back to MongoDB types"""
    if isinstance(obj, dict):
        # Check if it's an ObjectId representation
        if len(obj) == 1 and '$oid' in obj:
            return ObjectId(obj['$oid'])
        # Recursively process dictionary
        return {k: parse_mongo_types(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [parse_mongo_types(item) for item in obj]
    elif isinstance(obj, str):
        # Try to parse ISO datetime strings
        if 'T' in obj and (obj.endswith('Z') or '+' in obj or obj.count(':') >= 2):
            try:
                return datetime.fromisoformat(obj.replace('Z', '+00:00'))
            except:
                pass
    return obj

async def import_data():
    """Import data from backup file to MongoDB"""
    
    # Load environment variables
    env_path = '/app/backend/.env'
    if not os.path.exists(env_path):
        print("❌ Error: backend/.env file not found!")
        sys.exit(1)
    
    # Read .env file
    env_vars = {}
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                env_vars[key] = value.strip('"').strip("'")
    
    mongo_url = env_vars.get('MONGO_URL')
    db_name = env_vars.get('DB_NAME', 'test_database')
    
    if not mongo_url:
        print("❌ Error: MONGO_URL not found in backend/.env")
        sys.exit(1)
    
    print(f"🔗 Connecting to MongoDB...")
    print(f"   URL: {mongo_url[:50]}...")
    print(f"   Database: {db_name}\n")
    
    # Load backup data
    backup_file = '/app/mongodb_backup.json'
    if not os.path.exists(backup_file):
        print(f"❌ Error: Backup file not found at {backup_file}")
        sys.exit(1)
    
    print(f"📂 Loading backup file...")
    with open(backup_file, 'r') as f:
        backup_data = json.load(f)
    
    print(f"✓ Loaded {len(backup_data)} collections\n")
    
    # Connect to MongoDB
    try:
        client = AsyncIOMotorClient(mongo_url)
        db = client[db_name]
        
        # Test connection
        await client.admin.command('ping')
        print("✅ Successfully connected to MongoDB!\n")
        
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        sys.exit(1)
    
    # Import data
    total_imported = 0
    print("=" * 60)
    print("IMPORTING DATA")
    print("=" * 60 + "\n")
    
    for collection_name, documents in backup_data.items():
        if not documents:
            print(f"⊘ Skipping '{collection_name}' (empty)")
            continue
        
        collection = db[collection_name]
        
        # Parse MongoDB types in documents
        parsed_docs = [parse_mongo_types(doc) for doc in documents]
        
        try:
            # Clear existing data in collection (optional - comment out if you want to merge)
            await collection.delete_many({})
            
            # Insert documents
            if parsed_docs:
                await collection.insert_many(parsed_docs)
            
            count = len(parsed_docs)
            total_imported += count
            print(f"✓ Imported {count:>4} documents into '{collection_name}'")
            
        except Exception as e:
            print(f"❌ Error importing '{collection_name}': {e}")
    
    print("\n" + "=" * 60)
    print(f"✅ IMPORT COMPLETE")
    print(f"   Total documents imported: {total_imported}")
    print("=" * 60)
    
    client.close()

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("MongoDB Backup Import Tool")
    print("=" * 60 + "\n")
    
    asyncio.run(import_data())
