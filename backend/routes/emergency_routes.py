"""
Emergency Routes for Investigation and Restoration
"""
from fastapi import APIRouter, Depends, HTTPException, Header
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from typing import Optional

emergency_router = APIRouter(prefix="/emergency", tags=["emergency"])

# Will be initialized by init function
db = None
get_current_user = None

def init_emergency_routes(_db, _get_current_user):
    """Initialize emergency routes with dependencies"""
    global db, get_current_user
    db = _db
    get_current_user = _get_current_user

@emergency_router.get("/affected-users")
async def get_affected_users(authorization: Optional[str] = Header(None)):
    """
    Find users who paid for tokens but didn't receive them
    ADMIN ONLY - Uses Bearer token
    """
    from jose import jwt, JWTError
    import os
    
    # Extract token
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = authorization.replace("Bearer ", "")
    
    try:
        payload = jwt.decode(token, os.environ['JWT_SECRET_KEY'], algorithms=["HS256"])
        user_id = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    # Check admin
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user or user.get('role') != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # Check last 7 days
    cutoff_date = datetime.now(timezone.utc) - timedelta(days=7)
    
    # Find all completed buy/investment transactions
    transactions = await db.transactions.find({
        'created_at': {'$gte': cutoff_date},
        '$or': [
            {'tx_type': 'buy'},
            {'tx_type': 'investment'},
            {'tx_type': 'buy_p2p'}
        ],
        'status': {'$in': ['completed', 'pending']}
    }).sort('created_at', -1).to_list(1000)
    
    affected_users = []
    
    for tx in transactions:
        user_id_tx = tx.get('user_id') or tx.get('userId')
        property_id = tx.get('property_id') or tx.get('propertyId')
        
        # Handle different transaction formats
        if tx.get('tx_type') == 'investment':
            quantity = 0
            amount = tx.get('amount', 0)
            ref = tx.get('reference')
            if ref:
                inv = await db.investments.find_one({'transactionId': ref})
                if inv:
                    quantity = inv.get('tokensOwned', 0)
                    amount = inv.get('grandTotal', 0)
        else:
            quantity = tx.get('quantity', tx.get('token_quantity', 0))
            amount = tx.get('total_amount', tx.get('amount', 0))
        
        if not user_id_tx or not property_id:
            continue
        
        # Check if user has tokens
        holding = await db.user_tokens.find_one({
            'user_id': user_id_tx,
            'property_id': property_id,
            'status': 'active'
        })
        
        # Get user
        user_doc = await db.users.find_one({'id': user_id_tx}, {'_id': 0})
        
        if not user_doc:
            continue
        
        # Transaction completed but no holding
        if tx.get('status') == 'completed' and not holding and quantity > 0:
            affected_users.append({
                'user_id': user_id_tx,
                'user_email': user_doc.get('email'),
                'username': user_doc.get('username'),
                'current_balance': user_doc.get('balance', 0),
                'transaction_id': str(tx.get('id', tx.get('_id'))),
                'transaction_type': tx.get('tx_type'),
                'property_id': property_id,
                'quantity_lost': quantity,
                'amount_lost': abs(amount),
                'transaction_date': str(tx.get('created_at')),
            })
    
    total_lost = sum(u['amount_lost'] for u in affected_users)
    
    return {
        "success": True,
        "total_checked": len(transactions),
        "affected_count": len(affected_users),
        "total_money_lost": total_lost,
        "affected_users": affected_users
    }

@emergency_router.post("/restore-user/{user_id_to_restore}")
async def restore_user(
    user_id_to_restore: str,
    transaction_id: str,
    amount: float,
    quantity: float,
    property_id: str,
    authorization: Optional[str] = Header(None)
):
    """
    Restore a specific user's balance and tokens
    ADMIN ONLY - Uses Bearer token
    """
    from jose import jwt, JWTError
    import os
    
    # Extract token
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = authorization.replace("Bearer ", "")
    
    try:
        payload = jwt.decode(token, os.environ['JWT_SECRET_KEY'], algorithms=["HS256"])
        user_id = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    # Check admin
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user or user.get('role') != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    try:
        # Get user
        user_doc = await db.users.find_one({'id': user_id_to_restore}, {'_id': 0})
        if not user_doc:
            raise HTTPException(status_code=404, detail="User not found")
        
        # 1. Restore balance
        current_balance = user_doc.get('balance', 0)
        new_balance = current_balance + amount
        
        await db.users.update_one(
            {'id': user_id_to_restore},
            {'$set': {
                'balance': new_balance,
                'updatedAt': datetime.now(timezone.utc)
            }}
        )
        
        # 2. Create token holding
        property_doc = await db.properties.find_one({'id': property_id}, {'_id': 0})
        
        if property_doc:
            holding_id = str(uuid4())
            user_token = {
                "id": holding_id,
                "user_id": user_id_to_restore,
                "property_id": property_id,
                "token_symbol": property_doc.get('name', '').replace(' ', '-').upper()[:10],
                "quantity": quantity,
                "buy_price": amount / quantity if quantity > 0 else 0,
                "total_investment": amount,
                "current_value": quantity * property_doc.get('tokenPrice', 0),
                "certificate_id": None,
                "status": "active",
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc),
                "restored": True,
                "original_transaction_id": transaction_id,
                "restoration_date": datetime.now(timezone.utc)
            }
            
            await db.user_tokens.insert_one(user_token)
        
        # 3. Log restoration
        await db.emergency_restorations.insert_one({
            'restoration_id': str(uuid4()),
            'user_id': user_id_to_restore,
            'user_email': user_doc.get('email'),
            'restoration_type': 'token_purchase_data_loss',
            'balance_restored': amount,
            'tokens_restored': quantity,
            'original_transaction_id': transaction_id,
            'restored_at': datetime.now(timezone.utc),
            'restored_by': user_id
        })
        
        return {
            "success": True,
            "message": "User restored successfully",
            "user_email": user_doc.get('email'),
            "old_balance": current_balance,
            "new_balance": new_balance,
            "tokens_created": quantity
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Restoration failed: {str(e)}")



@emergency_router.post("/fix-duplicates")
async def fix_duplicate_user_tokens(authorization: Optional[str] = Header(None)):
    """
    Find and remove duplicate user_tokens entries
    ADMIN ONLY - Uses Bearer token
    """
    from jose import jwt, JWTError
    import os
    
    # Extract token
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = authorization.replace("Bearer ", "")
    
    try:
        payload = jwt.decode(token, os.environ['JWT_SECRET_KEY'], algorithms=["HS256"])
        user_id = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    # Check admin
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user or user.get('role') != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    try:
        # Find duplicates using aggregation
        pipeline = [
            {
                "$group": {
                    "_id": {"user_id": "$user_id", "property_id": "$property_id"},
                    "count": {"$sum": 1},
                    "docs": {"$push": "$_id"}
                }
            },
            {"$match": {"count": {"$gt": 1}}}
        ]
        
        dups = await db.user_tokens.aggregate(pipeline).to_list(None)
        
        print(f"[FIX_DUPLICATES] Found {len(dups)} duplicate groups")
        
        if len(dups) == 0:
            return {
                "success": True,
                "message": "No duplicates found. Database is clean.",
                "duplicates_found": 0,
                "duplicates_removed": 0
            }
        
        removed_count = 0
        duplicate_details = []
        
        for i in dups:
            keep = i['docs'][0]
            remove = i['docs'][1:]
            
            # Delete duplicates
            result = await db.user_tokens.delete_many({"_id": {"$in": remove}})
            removed_count += result.deleted_count
            
            duplicate_details.append({
                "user_id": i['_id']['user_id'],
                "property_id": i['_id']['property_id'],
                "duplicates_removed": len(remove)
            })
            
            print(f"[FIX] Removed {len(remove)} duplicates for user_id={i['_id']['user_id']}, property_id={i['_id']['property_id']}")
        
        return {
            "success": True,
            "message": f"Cleanup complete. Removed {removed_count} duplicate entries.",
            "duplicates_found": len(dups),
            "duplicates_removed": removed_count,
            "details": duplicate_details
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fix duplicates failed: {str(e)}")


@emergency_router.post("/add-test-balance")
async def add_test_balance(
    user_id: str,
    amount: float,
    authorization: Optional[str] = Header(None)
):
    """
    Add test balance to a specific user for testing purposes
    ADMIN ONLY - Uses Bearer token
    """
    from jose import jwt, JWTError
    import os
    
    # Extract token
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = authorization.replace("Bearer ", "")
    
    try:
        payload = jwt.decode(token, os.environ['JWT_SECRET_KEY'], algorithms=["HS256"])
        admin_user_id = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    # Check admin
    admin_user = await db.users.find_one({"id": admin_user_id}, {"_id": 0})
    if not admin_user or admin_user.get('role') != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    try:
        # Get user
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        old_balance = user.get('balance', 0)
        new_balance = old_balance + amount
        
        # Update balance only
        result = await db.users.update_one(
            {"id": user_id},
            {
                "$set": {
                    "balance": new_balance,
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=500, detail="Failed to update balance")
        
        print(f"[ADD_TEST_BALANCE] user={user_id}, old={old_balance}, added={amount}, new={new_balance}")
        
        return {
            "success": True,
            "message": f"Added ₹{amount} test balance to user {user_id}",
            "user_id": user_id,
            "old_balance": old_balance,
            "amount_added": amount,
            "new_balance": new_balance
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Add balance failed: {str(e)}")
