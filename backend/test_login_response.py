"""
Test login response creation
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from models.user import UserResponse, Token
from utils.auth import create_access_token
import os

load_dotenv()

async def test():
    try:
        client = AsyncIOMotorClient(os.environ.get('MONGO_URL'))
        db = client[os.environ.get('DB_NAME', 'test_database')]
        user_doc = await db.users.find_one({'email': 'avinashgoswami786@gmail.com'})
        
        # Serialize (remove _id)
        user_data = dict(user_doc)
        user_data.pop('_id', None)
        
        print(f"User data keys: {list(user_data.keys())}")
        print(f"createdAt: {user_data['createdAt']} (type: {type(user_data['createdAt'])})")
        
        # Try creating access token
        access_token = create_access_token(data={"sub": user_data['id']})
        print(f"✅ Access token created: {access_token[:20]}...")
        
        # Try creating UserResponse
        user_response = UserResponse(
            id=user_data['id'],
            email=user_data['email'],
            username=user_data['username'],
            balance=user_data['balance'],
            role=user_data.get('role', 'user'),
            createdAt=user_data['createdAt']
        )
        print(f"✅ UserResponse created: {user_response.email}")
        
        # Try creating Token
        token = Token(access_token=access_token, token_type="bearer", user=user_response)
        print(f"✅ Token created successfully")
        print(f"Token JSON: {token.model_dump_json()[:200]}...")
        
        client.close()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
