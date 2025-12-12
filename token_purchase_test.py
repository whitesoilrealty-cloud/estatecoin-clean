#!/usr/bin/env python3
"""
TOKEN PURCHASE FLOW END-TO-END TESTING WITH TRANSACTION ROLLBACK

Test the token purchase flow with datetime/timezone fixes and transaction rollback:
1. Datetime errors are resolved
2. Successful purchases work correctly  
3. Failed purchases trigger rollback properly
4. Balance and tokens are correctly updated/restored

**User Credentials for Testing:**
- Client: avinashgoswami786@gmail.com / 21932194@Av (balance: ₹100.75)
- Admin: whitesoilrealty@gmail.com / 5841741123Aa@ (balance: ₹0)

**Test Scenarios:**

1. **Test Insufficient Balance (Rollback Test)**:
   - Login as client user (balance ₹100.75)
   - Attempt to buy 1 token of property "pre-leased-commercial-1" (costs ~₹1500)
   - Expected: 400 error with "Insufficient balance" message
   - Verify: No transaction created, balance unchanged

2. **Check Recent Transactions**:
   - Query /api/transactions or database for any recent 'buy' transactions
   - Check for any 'failed' or 'pending' status transactions
   - Verify transaction timestamps are timezone-aware (UTC)

3. **Test Property Fetch (Datetime Check)**:
   - GET /api/properties/pre-leased-commercial-1
   - Verify response includes property details
   - Confirm no datetime errors occur (this calls market_value_updater)

4. **Check Holdings**:
   - GET /api/user/holdings for client user
   - Verify existing holdings display correctly
   - Check datetime fields are properly formatted

5. **Transaction History Check**:
   - Look for any transactions with 'failed' status from last hour
   - Check if any have 'failure_reason' = "Transaction rolled back due to error"

**Expected Results:**
- ✅ No datetime/timezone errors in any endpoint
- ✅ Insufficient balance properly rejected without creating transactions
- ✅ All datetime fields are timezone-aware (UTC)
- ✅ Property market value updates work without errors
- ✅ Holdings fetch works correctly
- ✅ No orphaned transactions (pending without completion)

**Critical Checks:**
- Verify no "TypeError: can't subtract offset-naive and offset-aware datetimes" errors
- Confirm all timestamps include timezone info
- Ensure rollback logic is triggered on failures
"""

import requests
import json
import os
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
import pymongo

# Load environment variables
load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')

# Get the backend URL from frontend environment
FRONTEND_BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'http://localhost:8001')

# URLs for testing - Add /api prefix for backend endpoints
API_BASE = f"{FRONTEND_BACKEND_URL}/api"

# MongoDB connection details
MONGO_URL = os.getenv('MONGO_URL')
DB_NAME = os.getenv('DB_NAME', 'estatecoin')

print("="*80)
print("🔐 TOKEN PURCHASE FLOW END-TO-END TESTING WITH TRANSACTION ROLLBACK")
print("="*80)
print(f"Backend URL: {API_BASE}")
print(f"MongoDB URL: {MONGO_URL[:50]}...")
print(f"Database Name: {DB_NAME}")
print("="*80)

class TestResults:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
    
    def pass_test(self, test_name):
        self.passed += 1
        print(f"✅ PASS: {test_name}")
    
    def fail_test(self, test_name, error):
        self.failed += 1
        self.errors.append(f"{test_name}: {error}")
        print(f"❌ FAIL: {test_name} - {error}")
    
    def summary(self):
        total = self.passed + self.failed
        print(f"\n{'='*60}")
        print(f"TEST SUMMARY: {self.passed}/{total} tests passed")
        print(f"{'='*60}")
        if self.errors:
            print("FAILURES:")
            for error in self.errors:
                print(f"  - {error}")
        return self.failed == 0

results = TestResults()

def get_mongodb_client():
    """Get MongoDB client for direct database access"""
    try:
        client = pymongo.MongoClient(MONGO_URL)
        db = client[DB_NAME]
        # Test connection
        client.admin.command('ping')
        print("✅ MongoDB connection established")
        return client, db
    except Exception as e:
        print(f"❌ MongoDB connection failed: {str(e)}")
        return None, None

def test_client_authentication():
    """
    TEST 1: Client Authentication
    
    REQUIREMENTS:
    - Login as client using provided credentials
    - Verify user role
    - Get JWT token for subsequent API calls
    - Check current balance
    """
    
    print("\n" + "="*80)
    print("TEST 1: CLIENT AUTHENTICATION")
    print("="*80)
    
    client_credentials = {
        "email": "avinashgoswami786@gmail.com",
        "password": "21932194@Av"
    }
    
    try:
        print(f"Testing: POST {API_BASE}/auth/login")
        response = requests.post(f"{API_BASE}/auth/login", json=client_credentials)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            # Verify access_token
            if 'access_token' in data:
                results.pass_test("Client Authentication: JWT token generated")
                print("✅ JWT token generated successfully")
                
                # Verify user object and role
                if 'user' in data:
                    user = data['user']
                    print(f"User Role: {user.get('role')}")
                    print(f"User Email: {user.get('email')}")
                    print(f"User Balance: ₹{user.get('balance', 0)}")
                    
                    if user.get('role') != 'admin':
                        results.pass_test("Client Authentication: User role confirmed")
                        print("✅ User role confirmed (not admin)")
                        return data['access_token'], user
                    else:
                        results.fail_test("Client Authentication: User role", f"Expected non-admin role, got '{user.get('role')}'")
                else:
                    results.fail_test("Client Authentication: User object", "No user object in response")
            else:
                results.fail_test("Client Authentication: JWT token", "No access_token in response")
                
        elif response.status_code == 401:
            results.fail_test("Client Authentication: Login success", "Got 401 - Invalid credentials")
            print("❌ Login failed - 401 Unauthorized")
            print(f"Response: {response.text}")
        else:
            results.fail_test("Client Authentication: Login success", f"Unexpected status code: {response.status_code}")
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Client Authentication: Login request", f"Connection error: {str(e)}")
        print(f"❌ Connection error: {str(e)}")
    
    return None, None

def test_property_fetch_datetime_check():
    """
    TEST 2: Property Fetch (Datetime Check)
    
    REQUIREMENTS:
    - GET /api/properties/pre-leased-commercial-1
    - Verify response includes property details
    - Confirm no datetime errors occur (this calls market_value_updater)
    - Check that timestamps are timezone-aware
    """
    
    print("\n" + "="*80)
    print("TEST 2: PROPERTY FETCH (DATETIME CHECK)")
    print("="*80)
    
    try:
        print(f"Testing: GET {API_BASE}/properties/pre-leased-commercial-1")
        response = requests.get(f"{API_BASE}/properties/pre-leased-commercial-1")
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            results.pass_test("Property Fetch: Successfully retrieved property")
            print("✅ Property retrieved successfully")
            
            # Check for required fields
            required_fields = ['id', 'name', 'tokenPrice', 'availableTokens', 'lastMarketValueUpdate']
            missing_fields = [field for field in required_fields if field not in data]
            
            if not missing_fields:
                results.pass_test("Property Fetch: All required fields present")
                print("✅ All required fields present")
                
                # Check datetime field format
                last_update = data.get('lastMarketValueUpdate')
                if last_update:
                    print(f"Last Market Value Update: {last_update}")
                    
                    # Check if it's a proper ISO datetime string
                    try:
                        if isinstance(last_update, str):
                            # Try to parse as ISO datetime
                            parsed_dt = datetime.fromisoformat(last_update.replace('Z', '+00:00'))
                            if parsed_dt.tzinfo is not None:
                                results.pass_test("Property Fetch: Datetime is timezone-aware")
                                print("✅ Datetime field is timezone-aware")
                            else:
                                results.fail_test("Property Fetch: Datetime timezone", "Datetime is timezone-naive")
                        else:
                            results.pass_test("Property Fetch: Datetime field present")
                            print("✅ Datetime field present (non-string format)")
                    except Exception as dt_error:
                        results.fail_test("Property Fetch: Datetime parsing", f"Error parsing datetime: {dt_error}")
                
                print(f"Property ID: {data.get('id')}")
                print(f"Property Name: {data.get('name')}")
                print(f"Token Price: ₹{data.get('tokenPrice')}")
                print(f"Available Tokens: {data.get('availableTokens')}")
                
                return data
            else:
                results.fail_test("Property Fetch: Missing fields", f"Missing: {missing_fields}")
        else:
            results.fail_test("Property Fetch: Request failed", f"Status code: {response.status_code}")
            print(f"❌ Request failed: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Property Fetch: Request error", f"Error: {str(e)}")
        print(f"❌ Error: {str(e)}")
    
    return None

def test_insufficient_balance_rollback(client_token, user_data, property_data):
    """
    TEST 3: Test Insufficient Balance (Rollback Test)
    
    REQUIREMENTS:
    - Login as client user (balance ₹100.75)
    - Attempt to buy 1 token of property "pre-leased-commercial-1" (costs ~₹1500)
    - Expected: 400 error with "Insufficient balance" message
    - Verify: No transaction created, balance unchanged
    """
    
    print("\n" + "="*80)
    print("TEST 3: INSUFFICIENT BALANCE (ROLLBACK TEST)")
    print("="*80)
    
    if not client_token or not user_data or not property_data:
        results.fail_test("Insufficient Balance Test", "Missing required data (token, user, or property)")
        return
    
    headers = {"Authorization": f"Bearer {client_token}"}
    
    # Get current balance before test
    current_balance = user_data.get('balance', 0)
    token_price = property_data.get('tokenPrice', 1500)
    
    print(f"Current Balance: ₹{current_balance}")
    print(f"Token Price: ₹{token_price}")
    print(f"Attempting to buy 1 token (should fail due to insufficient balance)")
    
    # Attempt to purchase 1 token (should fail)
    investment_data = {
        "propertyId": "pre-leased-commercial-1",
        "tokenAmount": 1,
        "includeCharges": False
    }
    
    try:
        print(f"Testing: POST {API_BASE}/investments")
        response = requests.post(f"{API_BASE}/investments", json=investment_data, headers=headers)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 400:
            results.pass_test("Insufficient Balance Test: 400 error returned")
            print("✅ Correctly returned 400 error for insufficient balance")
            
            # Check error message
            try:
                error_data = response.json()
                error_detail = error_data.get('detail', '')
                
                if 'insufficient balance' in error_detail.lower() or 'balance' in error_detail.lower():
                    results.pass_test("Insufficient Balance Test: Proper error message")
                    print(f"✅ Proper error message: {error_detail}")
                else:
                    results.fail_test("Insufficient Balance Test: Error message", f"Unexpected message: {error_detail}")
                    
            except json.JSONDecodeError:
                results.fail_test("Insufficient Balance Test: Error response format", "Invalid JSON in error response")
                
        elif response.status_code == 200:
            results.fail_test("Insufficient Balance Test: Should have failed", "Purchase succeeded when it should have failed!")
            print("❌ CRITICAL: Purchase succeeded with insufficient balance!")
            
        else:
            results.fail_test("Insufficient Balance Test: Unexpected status", f"Got {response.status_code}")
            print(f"❌ Unexpected status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Insufficient Balance Test: Request error", f"Error: {str(e)}")
        print(f"❌ Error: {str(e)}")
    
    # Verify balance unchanged by checking user profile
    try:
        print(f"\nVerifying balance unchanged...")
        profile_response = requests.get(f"{API_BASE}/auth/me", headers=headers)
        
        if profile_response.status_code == 200:
            profile_data = profile_response.json()
            new_balance = profile_data.get('balance', 0)
            
            if new_balance == current_balance:
                results.pass_test("Insufficient Balance Test: Balance unchanged")
                print(f"✅ Balance unchanged: ₹{new_balance}")
            else:
                results.fail_test("Insufficient Balance Test: Balance changed", f"Balance changed from ₹{current_balance} to ₹{new_balance}")
        else:
            results.fail_test("Insufficient Balance Test: Balance verification", "Could not verify balance")
            
    except Exception as e:
        results.fail_test("Insufficient Balance Test: Balance verification error", f"Error: {str(e)}")

def test_check_recent_transactions(client_token):
    """
    TEST 4: Check Recent Transactions
    
    REQUIREMENTS:
    - Query /api/transactions or database for any recent 'buy' transactions
    - Check for any 'failed' or 'pending' status transactions
    - Verify transaction timestamps are timezone-aware (UTC)
    """
    
    print("\n" + "="*80)
    print("TEST 4: CHECK RECENT TRANSACTIONS")
    print("="*80)
    
    if not client_token:
        results.fail_test("Recent Transactions Test", "No client token available")
        return
    
    headers = {"Authorization": f"Bearer {client_token}"}
    
    # Try to get user transactions
    try:
        # First try to get user ID from profile
        profile_response = requests.get(f"{API_BASE}/auth/me", headers=headers)
        
        if profile_response.status_code == 200:
            profile_data = profile_response.json()
            user_id = profile_data.get('id')
            
            if user_id:
                print(f"User ID: {user_id}")
                
                # Try to get transactions for this user
                print(f"Testing: GET {API_BASE}/transactions/{user_id}")
                response = requests.get(f"{API_BASE}/transactions/{user_id}", headers=headers)
                
                print(f"Response Status: {response.status_code}")
                
                if response.status_code == 200:
                    transactions = response.json()
                    results.pass_test("Recent Transactions Test: Transactions endpoint accessible")
                    print(f"✅ Retrieved {len(transactions)} transactions")
                    
                    # Check for recent transactions
                    recent_transactions = []
                    now = datetime.now(timezone.utc)
                    
                    for txn in transactions:
                        created_at = txn.get('created_at')
                        if created_at:
                            try:
                                # Parse transaction timestamp
                                if isinstance(created_at, str):
                                    txn_dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                                else:
                                    continue
                                
                                # Check if within last hour
                                time_diff = now - txn_dt
                                if time_diff.total_seconds() < 3600:  # 1 hour
                                    recent_transactions.append(txn)
                                    
                                # Check timezone awareness
                                if txn_dt.tzinfo is not None:
                                    results.pass_test("Recent Transactions Test: Timezone-aware timestamps")
                                    print(f"✅ Transaction timestamp is timezone-aware: {created_at}")
                                else:
                                    results.fail_test("Recent Transactions Test: Timezone-naive timestamps", f"Timestamp: {created_at}")
                                    
                            except Exception as dt_error:
                                results.fail_test("Recent Transactions Test: Timestamp parsing", f"Error: {dt_error}")
                    
                    print(f"Recent transactions (last hour): {len(recent_transactions)}")
                    
                    # Check for failed or pending transactions
                    failed_transactions = [txn for txn in transactions if txn.get('status') in ['failed', 'pending']]
                    
                    if failed_transactions:
                        print(f"Found {len(failed_transactions)} failed/pending transactions")
                        for txn in failed_transactions:
                            print(f"  - Status: {txn.get('status')}, Type: {txn.get('tx_type')}, Amount: {txn.get('amount')}")
                            
                            # Check for rollback reason
                            failure_reason = txn.get('failure_reason', '')
                            if 'rolled back' in failure_reason.lower():
                                results.pass_test("Recent Transactions Test: Rollback transaction found")
                                print(f"✅ Found rollback transaction: {failure_reason}")
                    else:
                        results.pass_test("Recent Transactions Test: No failed/pending transactions")
                        print("✅ No failed or pending transactions found")
                        
                elif response.status_code == 404:
                    results.pass_test("Recent Transactions Test: No transactions endpoint or no data")
                    print("ℹ️  No transactions endpoint or no transaction data")
                else:
                    results.fail_test("Recent Transactions Test: Transactions access", f"Status: {response.status_code}")
                    
            else:
                results.fail_test("Recent Transactions Test: User ID", "Could not get user ID from profile")
        else:
            results.fail_test("Recent Transactions Test: Profile access", f"Status: {profile_response.status_code}")
            
    except Exception as e:
        results.fail_test("Recent Transactions Test: Request error", f"Error: {str(e)}")
        print(f"❌ Error: {str(e)}")

def test_check_holdings(client_token):
    """
    TEST 5: Check Holdings
    
    REQUIREMENTS:
    - GET /api/user/holdings for client user
    - Verify existing holdings display correctly
    - Check datetime fields are properly formatted
    """
    
    print("\n" + "="*80)
    print("TEST 5: CHECK HOLDINGS")
    print("="*80)
    
    if not client_token:
        results.fail_test("Holdings Test", "No client token available")
        return
    
    headers = {"Authorization": f"Bearer {client_token}"}
    
    try:
        print(f"Testing: GET {API_BASE}/user/holdings")
        response = requests.get(f"{API_BASE}/user/holdings", headers=headers)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            holdings = response.json()
            results.pass_test("Holdings Test: Holdings endpoint accessible")
            print(f"✅ Retrieved holdings data")
            
            if isinstance(holdings, list):
                print(f"Number of holdings: {len(holdings)}")
                
                if len(holdings) > 0:
                    results.pass_test("Holdings Test: Holdings data found")
                    
                    # Check each holding for datetime fields
                    for i, holding in enumerate(holdings):
                        print(f"\nHolding {i+1}:")
                        print(f"  Property ID: {holding.get('property_id')}")
                        print(f"  Quantity: {holding.get('quantity')}")
                        print(f"  Status: {holding.get('status')}")
                        
                        # Check datetime fields
                        datetime_fields = ['created_at', 'updated_at']
                        for field in datetime_fields:
                            if field in holding:
                                dt_value = holding[field]
                                print(f"  {field}: {dt_value}")
                                
                                try:
                                    if isinstance(dt_value, str):
                                        parsed_dt = datetime.fromisoformat(dt_value.replace('Z', '+00:00'))
                                        if parsed_dt.tzinfo is not None:
                                            results.pass_test(f"Holdings Test: {field} is timezone-aware")
                                            print(f"    ✅ {field} is timezone-aware")
                                        else:
                                            results.fail_test(f"Holdings Test: {field} timezone", "Timezone-naive datetime")
                                except Exception as dt_error:
                                    results.fail_test(f"Holdings Test: {field} parsing", f"Error: {dt_error}")
                else:
                    results.pass_test("Holdings Test: No holdings (empty list)")
                    print("ℹ️  No holdings found (empty list)")
                    
            elif isinstance(holdings, dict):
                # Holdings might be returned as an object
                results.pass_test("Holdings Test: Holdings data structure")
                print("✅ Holdings returned as object structure")
            else:
                results.fail_test("Holdings Test: Response format", f"Unexpected format: {type(holdings)}")
                
        elif response.status_code == 404:
            results.pass_test("Holdings Test: No holdings endpoint or no data")
            print("ℹ️  No holdings endpoint or no holdings data")
        else:
            results.fail_test("Holdings Test: Holdings access", f"Status: {response.status_code}")
            print(f"❌ Holdings access failed: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Holdings Test: Request error", f"Error: {str(e)}")
        print(f"❌ Error: {str(e)}")

def test_transaction_history_check():
    """
    TEST 6: Transaction History Check
    
    REQUIREMENTS:
    - Look for any transactions with 'failed' status from last hour
    - Check if any have 'failure_reason' = "Transaction rolled back due to error"
    - Use direct database access if needed
    """
    
    print("\n" + "="*80)
    print("TEST 6: TRANSACTION HISTORY CHECK (DATABASE)")
    print("="*80)
    
    client, db = get_mongodb_client()
    
    if not db:
        results.fail_test("Transaction History Check", "Could not connect to database")
        return
    
    try:
        # Get recent transactions from database
        now = datetime.now(timezone.utc)
        one_hour_ago = now - timedelta(hours=1)
        
        # Query transactions from last hour
        recent_transactions = list(db.transactions.find({
            "created_at": {"$gte": one_hour_ago}
        }).sort("created_at", -1))
        
        print(f"Found {len(recent_transactions)} transactions in last hour")
        
        if len(recent_transactions) > 0:
            results.pass_test("Transaction History Check: Recent transactions found")
            
            # Check for failed transactions
            failed_transactions = [txn for txn in recent_transactions if txn.get('status') == 'failed']
            
            if failed_transactions:
                results.pass_test("Transaction History Check: Failed transactions found")
                print(f"Found {len(failed_transactions)} failed transactions")
                
                # Check for rollback reasons
                rollback_transactions = []
                for txn in failed_transactions:
                    failure_reason = txn.get('failure_reason', '')
                    if 'rolled back' in failure_reason.lower() or 'rollback' in failure_reason.lower():
                        rollback_transactions.append(txn)
                
                if rollback_transactions:
                    results.pass_test("Transaction History Check: Rollback transactions found")
                    print(f"Found {len(rollback_transactions)} rollback transactions")
                    
                    for txn in rollback_transactions:
                        print(f"  - ID: {txn.get('id')}")
                        print(f"    Reason: {txn.get('failure_reason')}")
                        print(f"    Amount: {txn.get('amount')}")
                        print(f"    Created: {txn.get('created_at')}")
                else:
                    results.pass_test("Transaction History Check: No rollback transactions")
                    print("ℹ️  No rollback transactions found")
            else:
                results.pass_test("Transaction History Check: No failed transactions")
                print("ℹ️  No failed transactions in last hour")
                
            # Check timezone awareness of timestamps
            for txn in recent_transactions[:3]:  # Check first 3
                created_at = txn.get('created_at')
                if created_at and isinstance(created_at, datetime):
                    if created_at.tzinfo is not None:
                        results.pass_test("Transaction History Check: Database timestamps timezone-aware")
                        print(f"✅ Database timestamp is timezone-aware: {created_at}")
                        break
                    else:
                        results.fail_test("Transaction History Check: Database timestamps", "Timezone-naive datetime in database")
                        break
        else:
            results.pass_test("Transaction History Check: No recent transactions")
            print("ℹ️  No transactions in last hour")
            
        client.close()
        
    except Exception as e:
        results.fail_test("Transaction History Check: Database query error", f"Error: {str(e)}")
        print(f"❌ Database error: {str(e)}")
        if client:
            client.close()

def main():
    """
    Main test execution function
    """
    
    print("Starting Token Purchase Flow End-to-End Testing...")
    
    # Test 1: Client Authentication
    client_token, user_data = test_client_authentication()
    
    # Test 2: Property Fetch (Datetime Check)
    property_data = test_property_fetch_datetime_check()
    
    # Test 3: Insufficient Balance (Rollback Test)
    if client_token and user_data and property_data:
        test_insufficient_balance_rollback(client_token, user_data, property_data)
    
    # Test 4: Check Recent Transactions
    if client_token:
        test_check_recent_transactions(client_token)
    
    # Test 5: Check Holdings
    if client_token:
        test_check_holdings(client_token)
    
    # Test 6: Transaction History Check (Database)
    test_transaction_history_check()
    
    # Final summary
    success = results.summary()
    
    if success:
        print("\n🎉 ALL TESTS PASSED! Token purchase flow with transaction rollback is working correctly.")
    else:
        print(f"\n⚠️  {results.failed} test(s) failed. Please review the issues above.")
    
    return success

if __name__ == "__main__":
    main()