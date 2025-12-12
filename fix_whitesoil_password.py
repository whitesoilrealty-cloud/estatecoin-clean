#!/usr/bin/env python3
import asyncio
import sys
import os
from dotenv import load_dotenv

# Load environment
load_dotenv('/app/backend/.env')

sys.path.insert(0, '/app/backend')

from utils.auth import get_password_hash, verify_password
from motor.motor_asyncio import AsyncIOMotorClient

async def fix_password():
    mongo_url = os.environ.get('MONGO_URL')
    print(f"Connecting to MongoDB Atlas...")
    
    client = AsyncIOMotorClient(mongo_url)
    db = client['estatecoin']
    
    # Get current user
    user = await db.users.find_one({'email': 'whitesoilrealty@gmail.com'})
    
    if user:
        print(f"✅ User found: whitesoilrealty@gmail.com")
        print(f"Current hash: {user['hashedPassword'][:50]}...")
        
        # Test current password
        test_password = '5841741123Aa@'
        is_valid = verify_password(test_password, user['hashedPassword'])
        print(f"Current password verification: {'✅ VALID' if is_valid else '❌ INVALID'}")
        
        if not is_valid:
            # Generate new hash
            new_hash = get_password_hash(test_password)
            print(f"Generating new hash...")
            
            # Verify new hash works
            test_new = verify_password(test_password, new_hash)
            print(f"New hash verification: {'✅ VALID' if test_new else '❌ INVALID'}")
            
            if test_new:
                # Update in database
                result = await db.users.update_one(
                    {'email': 'whitesoilrealty@gmail.com'},
                    {'$set': {'hashedPassword': new_hash}}
                )
                print(f"✅ Updated database: {result.modified_count} documents")
                
                # Verify it's updated
                updated_user = await db.users.find_one({'email': 'whitesoilrealty@gmail.com'})
                final_check = verify_password(test_password, updated_user['hashedPassword'])
                print(f"Final verification: {'✅ SUCCESS' if final_check else '❌ FAILED'}")
        else:
            print("✅ Password hash is already correct!")
    else:
        print("❌ User not found")
    
    client.close()

if __name__ == '__main__':
    asyncio.run(fix_password())
