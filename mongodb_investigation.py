#!/usr/bin/env python3
"""
URGENT: MongoDB Database Investigation Script

CONTEXT:
- User: avinashgoswami786@gmail.com
- Expected balance: ₹36,319.15
- Expected holdings: 10 items
- MongoDB Atlas cluster: cluster0.enz1gpp.mongodb.net
- Credentials: whitesoilrealty_db_user / Simple123Password

DATABASES TO CHECK:
1. estatecoin
2. estatecoin-prod-test_database
3. test_database

TASK:
1. Connect to MongoDB Atlas using the credentials above
2. Check EACH database for a users collection
3. Search for user with email: avinashgoswami786@gmail.com
4. Report which database contains this user
5. Report the user's balance and number of holdings in each database found
"""

import pymongo
from datetime import datetime
import json

# Connection details from review request
MONGO_HOST = "cluster0.enz1gpp.mongodb.net"
MONGO_USER = "whitesoilrealty_db_user"
MONGO_PASS = "Simple123Password"
TARGET_EMAIL = "avinashgoswami786@gmail.com"
EXPECTED_BALANCE = 36319.15
EXPECTED_HOLDINGS = 10

# Databases to check
DATABASES_TO_CHECK = [
    "estatecoin",
    "estatecoin-prod-test_database", 
    "test_database"
]

def create_connection_string(database_name):
    """Create MongoDB connection string for specific database"""
    return f"mongodb+srv://{MONGO_USER}:{MONGO_PASS}@{MONGO_HOST}/{database_name}?retryWrites=true&w=majority"

def investigate_database(database_name):
    """Investigate a specific database for the target user"""
    print(f"\n{'='*80}")
    print(f"🔍 INVESTIGATING DATABASE: {database_name}")
    print(f"{'='*80}")
    
    connection_string = create_connection_string(database_name)
    
    try:
        # Connect to MongoDB
        client = pymongo.MongoClient(connection_string, serverSelectionTimeoutMS=10000)
        db = client[database_name]
        
        # Test connection
        client.admin.command('ping')
        print(f"✅ Successfully connected to database: {database_name}")
        
        # List collections
        collections = db.list_collection_names()
        print(f"📚 Collections found ({len(collections)}): {', '.join(collections)}")
        
        # Check if users collection exists
        if 'users' not in collections:
            print(f"❌ No 'users' collection found in {database_name}")
            client.close()
            return None
        
        print(f"✅ 'users' collection found")
        
        # Count total users
        total_users = db.users.count_documents({})
        print(f"👥 Total users in database: {total_users}")
        
        # Search for target user
        print(f"\n🔍 Searching for user: {TARGET_EMAIL}")
        user = db.users.find_one({"email": TARGET_EMAIL})
        
        if not user:
            print(f"❌ User {TARGET_EMAIL} NOT FOUND in {database_name}")
            client.close()
            return None
        
        print(f"✅ USER FOUND in {database_name}!")
        
        # Extract user details
        user_id = user.get('id', 'N/A')
        balance = user.get('balance', 0)
        full_name = user.get('fullName', 'N/A')
        role = user.get('role', 'N/A')
        created_at = user.get('createdAt', 'N/A')
        
        print(f"\n📋 USER DETAILS:")
        print(f"   User ID: {user_id}")
        print(f"   Full Name: {full_name}")
        print(f"   Email: {user.get('email', 'N/A')}")
        print(f"   Role: {role}")
        print(f"   Balance: ₹{balance:,.2f}")
        print(f"   Created At: {created_at}")
        
        # Check if balance matches expected
        if abs(balance - EXPECTED_BALANCE) < 0.01:
            print(f"✅ BALANCE MATCHES EXPECTED: ₹{EXPECTED_BALANCE:,.2f}")
        else:
            print(f"⚠️  Balance differs from expected ₹{EXPECTED_BALANCE:,.2f} (difference: ₹{balance - EXPECTED_BALANCE:,.2f})")
        
        # Check for holdings/investments
        holdings_count = 0
        holdings_details = []
        
        # Check user_tokens collection for holdings
        if 'user_tokens' in collections:
            user_holdings = list(db.user_tokens.find({"user_id": user_id}))
            holdings_count += len(user_holdings)
            
            print(f"\n🏢 USER TOKENS/HOLDINGS:")
            for holding in user_holdings:
                property_id = holding.get('property_id', 'N/A')
                quantity = holding.get('quantity', 0)
                total_investment = holding.get('total_investment', 0)
                status = holding.get('status', 'N/A')
                
                holdings_details.append({
                    'type': 'user_tokens',
                    'property_id': property_id,
                    'quantity': quantity,
                    'investment': total_investment,
                    'status': status
                })
                
                print(f"   Property: {property_id}")
                print(f"   Quantity: {quantity}")
                print(f"   Investment: ₹{total_investment:,.2f}")
                print(f"   Status: {status}")
                print(f"   ---")
        
        # Check investments collection
        if 'investments' in collections:
            user_investments = list(db.investments.find({"userId": user_id}))
            investments_count = len(user_investments)
            
            print(f"\n💰 INVESTMENTS ({investments_count}):")
            for investment in user_investments:
                property_id = investment.get('propertyId', 'N/A')
                tokens_owned = investment.get('tokensOwned', 0)
                investment_value = investment.get('investmentValue', 0)
                purchase_date = investment.get('purchaseDate', 'N/A')
                
                holdings_details.append({
                    'type': 'investments',
                    'property_id': property_id,
                    'tokens_owned': tokens_owned,
                    'investment_value': investment_value,
                    'purchase_date': purchase_date
                })
                
                print(f"   Property: {property_id}")
                print(f"   Tokens Owned: {tokens_owned}")
                print(f"   Investment Value: ₹{investment_value:,.2f}")
                print(f"   Purchase Date: {purchase_date}")
                print(f"   ---")
        
        # Check orders collection
        if 'orders' in collections:
            user_orders = list(db.orders.find({"userId": user_id}))
            orders_count = len(user_orders)
            print(f"\n📋 ORDERS ({orders_count}):")
            for order in user_orders[:5]:  # Show first 5
                order_type = order.get('orderType', 'N/A')
                property_id = order.get('propertyId', 'N/A')
                quantity = order.get('quantity', 0)
                price = order.get('price', 0)
                status = order.get('status', 'N/A')
                
                print(f"   Type: {order_type}, Property: {property_id}, Qty: {quantity}, Price: ₹{price}, Status: {status}")
        
        # Check transactions collection
        if 'transactions' in collections:
            user_transactions = list(db.transactions.find({"user_id": user_id}).limit(10))
            transactions_count = db.transactions.count_documents({"user_id": user_id})
            print(f"\n💳 TRANSACTIONS ({transactions_count} total, showing last 10):")
            for tx in user_transactions:
                tx_type = tx.get('tx_type', 'N/A')
                amount = tx.get('amount', 0)
                status = tx.get('status', 'N/A')
                created_at = tx.get('created_at', 'N/A')
                
                print(f"   Type: {tx_type}, Amount: ₹{amount:,.2f}, Status: {status}, Date: {created_at}")
        
        total_holdings = len(holdings_details)
        print(f"\n📊 HOLDINGS SUMMARY:")
        print(f"   Total Holdings/Investments: {total_holdings}")
        print(f"   Expected Holdings: {EXPECTED_HOLDINGS}")
        
        if total_holdings == EXPECTED_HOLDINGS:
            print(f"✅ HOLDINGS COUNT MATCHES EXPECTED: {EXPECTED_HOLDINGS}")
        else:
            print(f"⚠️  Holdings count differs from expected {EXPECTED_HOLDINGS} (difference: {total_holdings - EXPECTED_HOLDINGS})")
        
        client.close()
        
        return {
            'database': database_name,
            'user_found': True,
            'user_id': user_id,
            'balance': balance,
            'balance_matches': abs(balance - EXPECTED_BALANCE) < 0.01,
            'holdings_count': total_holdings,
            'holdings_matches': total_holdings == EXPECTED_HOLDINGS,
            'holdings_details': holdings_details,
            'full_name': full_name,
            'role': role,
            'created_at': created_at
        }
        
    except Exception as e:
        print(f"❌ Error investigating {database_name}: {str(e)}")
        return {
            'database': database_name,
            'user_found': False,
            'error': str(e)
        }

def main():
    """Main investigation function"""
    print("="*100)
    print("🔍 MONGODB DATABASE INVESTIGATION - USER DATA LOCATION")
    print("="*100)
    print(f"Target User: {TARGET_EMAIL}")
    print(f"Expected Balance: ₹{EXPECTED_BALANCE:,.2f}")
    print(f"Expected Holdings: {EXPECTED_HOLDINGS}")
    print(f"MongoDB Cluster: {MONGO_HOST}")
    print(f"Databases to check: {', '.join(DATABASES_TO_CHECK)}")
    print("="*100)
    
    results = []
    
    # Investigate each database
    for database_name in DATABASES_TO_CHECK:
        result = investigate_database(database_name)
        if result:
            results.append(result)
    
    # Summary report
    print(f"\n{'='*100}")
    print("📋 INVESTIGATION SUMMARY REPORT")
    print(f"{'='*100}")
    
    databases_with_user = [r for r in results if r.get('user_found', False)]
    
    if not databases_with_user:
        print(f"❌ USER {TARGET_EMAIL} NOT FOUND in any of the checked databases!")
        print("   Possible reasons:")
        print("   1. User exists in a different database not checked")
        print("   2. User email is different (typo, case sensitivity)")
        print("   3. User was deleted or never created")
        print("   4. Connection/authentication issues")
    else:
        print(f"✅ USER {TARGET_EMAIL} FOUND in {len(databases_with_user)} database(s):")
        
        for result in databases_with_user:
            db_name = result['database']
            balance = result['balance']
            holdings_count = result['holdings_count']
            balance_match = "✅ MATCHES" if result['balance_matches'] else "⚠️ DIFFERS"
            holdings_match = "✅ MATCHES" if result['holdings_matches'] else "⚠️ DIFFERS"
            
            print(f"\n🗄️  DATABASE: {db_name}")
            print(f"   User ID: {result['user_id']}")
            print(f"   Full Name: {result['full_name']}")
            print(f"   Role: {result['role']}")
            print(f"   Balance: ₹{balance:,.2f} {balance_match}")
            print(f"   Holdings: {holdings_count} items {holdings_match}")
            print(f"   Created: {result['created_at']}")
            
            if result['balance_matches'] and result['holdings_matches']:
                print(f"   🎯 THIS IS LIKELY THE CORRECT DATABASE!")
    
    # Recommendations
    print(f"\n{'='*100}")
    print("💡 RECOMMENDATIONS")
    print(f"{'='*100}")
    
    if databases_with_user:
        correct_databases = [r for r in databases_with_user if r['balance_matches'] and r['holdings_matches']]
        
        if correct_databases:
            db_name = correct_databases[0]['database']
            print(f"✅ USE DATABASE: {db_name}")
            print(f"   This database contains the user with matching balance and holdings count.")
            print(f"   Connection string: mongodb+srv://{MONGO_USER}:***@{MONGO_HOST}/{db_name}")
        else:
            print("⚠️  No database has both matching balance and holdings count.")
            print("   Review the differences and determine which database is correct.")
            print("   Consider checking:")
            print("   - Recent transactions that might explain balance differences")
            print("   - Holdings in different collections (user_tokens vs investments)")
            print("   - Data migration or synchronization issues")
    else:
        print("❌ User not found in any checked database.")
        print("   Next steps:")
        print("   1. Verify the email address is correct")
        print("   2. Check other databases in the cluster")
        print("   3. Verify MongoDB credentials and permissions")
        print("   4. Check if user exists with different email format")
    
    print(f"\n{'='*100}")
    print("🔍 INVESTIGATION COMPLETE")
    print(f"{'='*100}")

if __name__ == "__main__":
    main()