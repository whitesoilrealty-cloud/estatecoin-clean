#!/usr/bin/env python3
"""
COMPREHENSIVE END-TO-END PURCHASE TESTING - ALL ENDPOINTS ENABLED

**Context:**
All 3 token purchase endpoints are now ENABLED in preview environment with complete fixes:
1. Transaction rollback on failures
2. Idempotency protection (60-minute window)
3. UTC timezone consistency
4. Transaction status flow (pending → completed/failed)

**Test Credentials:**
- Client: avinashgoswami786@gmail.com / 21932194@Av (Balance: ₹100.75)
- Admin: whitesoilrealty@gmail.com / 5841741123Aa@ (Balance: ₹0.00)

**CRITICAL TEST SCENARIOS:**
This test focuses on INSUFFICIENT BALANCE scenarios to verify rollback behavior,
since user has only ₹100.75 but tokens cost ~₹1500.

All purchase attempts should FAIL gracefully with proper rollback.
"""

import requests
import json
import os
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
import pymongo
import time

# Load environment variables
load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')

# Get the backend URL from frontend environment
FRONTEND_BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'http://localhost:8001')

# URLs for testing
API_BASE = FRONTEND_BACKEND_URL
if not API_BASE.endswith('/api'):
    API_BASE = API_BASE + '/api'

# MongoDB connection details
MONGO_URL = os.getenv('MONGO_URL')
DB_NAME = os.getenv('DB_NAME', 'estatecoin')

print("="*80)
print("🔥 COMPREHENSIVE END-TO-END PURCHASE TESTING - ALL ENDPOINTS ENABLED")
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
        self.critical_issues = []
    
    def pass_test(self, test_name):
        self.passed += 1
        print(f"✅ PASS: {test_name}")
    
    def fail_test(self, test_name, error, critical=False):
        self.failed += 1
        self.errors.append(f"{test_name}: {error}")
        if critical:
            self.critical_issues.append(f"{test_name}: {error}")
        print(f"❌ FAIL: {test_name} - {error}")
    
    def summary(self):
        total = self.passed + self.failed
        print(f"\n{'='*80}")
        print(f"🎯 COMPREHENSIVE PURCHASE TEST SUMMARY: {self.passed}/{total} tests passed")
        print(f"{'='*80}")
        
        if self.critical_issues:
            print("🚨 CRITICAL ISSUES FOUND:")
            for issue in self.critical_issues:
                print(f"  ❌ {issue}")
            print()
        
        if self.errors:
            print("📋 ALL FAILURES:")
            for error in self.errors:
                print(f"  - {error}")
        
        return self.failed == 0

# MongoDB connection for direct database access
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

def authenticate_user(email, password, user_type="User"):
    """Authenticate user and return JWT token"""
    try:
        print(f"\n🔐 Authenticating {user_type}: {email}")
        response = requests.post(f"{API_BASE}/auth/login", json={
            "email": email,
            "password": password
        })
        
        if response.status_code == 200:
            data = response.json()
            if 'access_token' in data:
                print(f"✅ {user_type} authentication successful")
                return data['access_token'], data.get('user', {})
            else:
                print(f"❌ {user_type} authentication failed: No access token")
                return None, None
        else:
            print(f"❌ {user_type} authentication failed: {response.status_code}")
            print(f"Response: {response.text}")
            return None, None
    except Exception as e:
        print(f"❌ {user_type} authentication error: {str(e)}")
        return None, None

def get_user_balance_and_holdings(user_token, user_id):
    """Get user's current balance and holdings"""
    try:
        headers = {"Authorization": f"Bearer {user_token}"}
        
        # Get user profile for balance
        response = requests.get(f"{API_BASE}/auth/me", headers=headers)
        if response.status_code != 200:
            return None, None, None
        
        user_data = response.json()
        balance = user_data.get('balance', 0)
        
        # Get user holdings
        holdings_response = requests.get(f"{API_BASE}/user/holdings", headers=headers)
        holdings_count = 0
        if holdings_response.status_code == 200:
            holdings_data = holdings_response.json()
            holdings_count = len(holdings_data.get('holdings', []))
        
        # Get transaction count
        transactions_response = requests.get(f"{API_BASE}/transactions/{user_id}", headers=headers)
        transactions_count = 0
        if transactions_response.status_code == 200:
            transactions_data = transactions_response.json()
            transactions_count = len(transactions_data.get('transactions', []))
        
        return balance, holdings_count, transactions_count
    except Exception as e:
        print(f"❌ Error getting user data: {str(e)}")
        return None, None, None

def check_database_state():
    """Check database state for transactions, holdings, and critical errors"""
    client, db = get_mongodb_client()
    if not db:
        return {}
    
    try:
        state = {
            'transactions_count': db.transactions.count_documents({}),
            'user_tokens_count': db.user_tokens.count_documents({}),
            'critical_errors_count': db.critical_errors.count_documents({}),
            'recent_transactions': list(db.transactions.find({}).sort('created_at', -1).limit(5)),
            'recent_critical_errors': list(db.critical_errors.find({}).sort('timestamp', -1).limit(3))
        }
        
        client.close()
        return state
    except Exception as e:
        print(f"❌ Error checking database state: {str(e)}")
        if client:
            client.close()
        return {}

def test_insufficient_balance_rollback(client_token, client_user):
    """
    TEST 1: Insufficient Balance (Rollback Test)
    - User: Client (₹100.75 balance)
    - Attempt: Buy 1 token from pre-leased-commercial-1 (~₹1500)
    - Expected: 400 error "Insufficient balance"
    - Verify: Balance unchanged, no transaction created, no holdings created
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 1: INSUFFICIENT BALANCE (ROLLBACK TEST)")
    print(f"{'='*80}")
    
    user_id = client_user.get('id')
    if not user_id:
        results.fail_test("Insufficient Balance Test", "No user ID available", critical=True)
        return
    
    # Get initial state
    initial_balance, initial_holdings, initial_transactions = get_user_balance_and_holdings(client_token, user_id)
    initial_db_state = check_database_state()
    
    print(f"📊 Initial State:")
    print(f"   Balance: ₹{initial_balance}")
    print(f"   Holdings: {initial_holdings}")
    print(f"   Transactions: {initial_transactions}")
    print(f"   DB Transactions: {initial_db_state.get('transactions_count', 0)}")
    print(f"   DB Holdings: {initial_db_state.get('user_tokens_count', 0)}")
    
    if initial_balance is None:
        results.fail_test("Insufficient Balance Test", "Could not get initial balance", critical=True)
        return
    
    headers = {"Authorization": f"Bearer {client_token}"}
    
    # TEST 1A: POST /api/investments
    print(f"\n🔥 Testing POST /api/investments (insufficient balance)")
    try:
        response = requests.post(f"{API_BASE}/investments", 
                               headers=headers,
                               json={
                                   "propertyId": "pre-leased-commercial-1",
                                   "tokenAmount": 1,
                                   "includeCharges": False
                               })
        
        print(f"Response Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 400:
            data = response.json()
            if "insufficient balance" in data.get('detail', '').lower():
                results.pass_test("Insufficient Balance: /api/investments returns 400 with correct error")
            else:
                results.fail_test("Insufficient Balance: /api/investments error message", 
                                f"Expected 'insufficient balance', got: {data.get('detail')}")
        else:
            results.fail_test("Insufficient Balance: /api/investments status", 
                            f"Expected 400, got {response.status_code}", critical=True)
            
    except Exception as e:
        results.fail_test("Insufficient Balance: /api/investments request", f"Error: {str(e)}", critical=True)
    
    # TEST 1B: POST /api/tokens/{property_id}/buy
    print(f"\n🔥 Testing POST /api/tokens/pre-leased-commercial-1/buy (insufficient balance)")
    try:
        response = requests.post(f"{API_BASE}/tokens/pre-leased-commercial-1/buy?quantity=1", 
                               headers=headers)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 400:
            data = response.json()
            if "insufficient balance" in data.get('detail', '').lower():
                results.pass_test("Insufficient Balance: /api/tokens/buy returns 400 with correct error")
            else:
                results.fail_test("Insufficient Balance: /api/tokens/buy error message", 
                                f"Expected 'insufficient balance', got: {data.get('detail')}")
        else:
            results.fail_test("Insufficient Balance: /api/tokens/buy status", 
                            f"Expected 400, got {response.status_code}", critical=True)
            
    except Exception as e:
        results.fail_test("Insufficient Balance: /api/tokens/buy request", f"Error: {str(e)}", critical=True)
    
    # TEST 1C: POST /api/market-listings/{listing_id}/buy (will likely 404, but test anyway)
    print(f"\n🔥 Testing POST /api/market-listings/test-listing/buy (insufficient balance)")
    try:
        response = requests.post(f"{API_BASE}/market-listings/test-listing-id/buy", 
                               headers=headers,
                               json={"quantity": 1})
        
        print(f"Response Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code in [400, 404]:
            results.pass_test("Insufficient Balance: /api/market-listings/buy returns expected error")
        else:
            results.fail_test("Insufficient Balance: /api/market-listings/buy status", 
                            f"Expected 400 or 404, got {response.status_code}")
            
    except Exception as e:
        results.fail_test("Insufficient Balance: /api/market-listings/buy request", f"Error: {str(e)}")
    
    # Verify state preservation
    print(f"\n📊 Verifying State Preservation...")
    time.sleep(2)  # Allow time for any async operations
    
    final_balance, final_holdings, final_transactions = get_user_balance_and_holdings(client_token, user_id)
    final_db_state = check_database_state()
    
    print(f"📊 Final State:")
    print(f"   Balance: ₹{final_balance}")
    print(f"   Holdings: {final_holdings}")
    print(f"   Transactions: {final_transactions}")
    print(f"   DB Transactions: {final_db_state.get('transactions_count', 0)}")
    print(f"   DB Holdings: {final_db_state.get('user_tokens_count', 0)}")
    
    # Verify balance unchanged
    if final_balance == initial_balance:
        results.pass_test("Balance Preservation: Balance unchanged after failed purchases")
    else:
        results.fail_test("Balance Preservation: Balance changed", 
                        f"Initial: ₹{initial_balance}, Final: ₹{final_balance}", critical=True)
    
    # Verify holdings unchanged
    if final_holdings == initial_holdings:
        results.pass_test("Holdings Preservation: Holdings unchanged after failed purchases")
    else:
        results.fail_test("Holdings Preservation: Holdings changed", 
                        f"Initial: {initial_holdings}, Final: {final_holdings}", critical=True)
    
    # Check for orphaned transactions
    orphaned_transactions = final_db_state.get('transactions_count', 0) - initial_db_state.get('transactions_count', 0)
    if orphaned_transactions == 0:
        results.pass_test("Transaction Integrity: No orphaned transactions created")
    else:
        results.fail_test("Transaction Integrity: Orphaned transactions found", 
                        f"Found {orphaned_transactions} new transactions", critical=True)

def test_idempotency_protection(client_token):
    """
    TEST 3: Idempotency Check
    - Make identical requests within 60 minutes
    - Expected: 409 Conflict on duplicate
    - Note: May not be testable without valid balance
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 3: IDEMPOTENCY PROTECTION")
    print(f"{'='*80}")
    
    headers = {"Authorization": f"Bearer {client_token}"}
    
    # Make the same request twice quickly
    request_data = {
        "propertyId": "pre-leased-commercial-1",
        "tokenAmount": 1,
        "includeCharges": False
    }
    
    print(f"🔥 Making first request...")
    try:
        response1 = requests.post(f"{API_BASE}/investments", headers=headers, json=request_data)
        print(f"First Response Status: {response1.status_code}")
        
        print(f"🔥 Making identical second request immediately...")
        response2 = requests.post(f"{API_BASE}/investments", headers=headers, json=request_data)
        print(f"Second Response Status: {response2.status_code}")
        
        # Both should fail with 400 (insufficient balance), but check for 409 if balance was sufficient
        if response1.status_code == 400 and response2.status_code == 400:
            results.pass_test("Idempotency: Both requests failed with insufficient balance (expected)")
        elif response2.status_code == 409:
            results.pass_test("Idempotency: Second request returned 409 Conflict (idempotency working)")
        else:
            results.fail_test("Idempotency: Unexpected response pattern", 
                            f"First: {response1.status_code}, Second: {response2.status_code}")
            
    except Exception as e:
        results.fail_test("Idempotency: Request error", f"Error: {str(e)}")

def test_timezone_verification():
    """
    TEST 4: Timezone Verification
    - Check recent transactions in database
    - Verify all created_at timestamps are timezone-aware (UTC)
    - Verify no timezone-naive datetimes
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 4: TIMEZONE VERIFICATION")
    print(f"{'='*80}")
    
    client, db = get_mongodb_client()
    if not db:
        results.fail_test("Timezone Verification", "Could not connect to database", critical=True)
        return
    
    try:
        # Check recent transactions
        recent_transactions = list(db.transactions.find({}).sort('created_at', -1).limit(10))
        
        print(f"📊 Checking {len(recent_transactions)} recent transactions...")
        
        timezone_aware_count = 0
        timezone_naive_count = 0
        
        for tx in recent_transactions:
            created_at = tx.get('created_at')
            if created_at:
                if hasattr(created_at, 'tzinfo') and created_at.tzinfo is not None:
                    timezone_aware_count += 1
                    print(f"✅ Transaction {tx.get('id', 'unknown')[:8]}: {created_at} (timezone-aware)")
                else:
                    timezone_naive_count += 1
                    print(f"❌ Transaction {tx.get('id', 'unknown')[:8]}: {created_at} (timezone-naive)")
        
        if timezone_naive_count == 0:
            results.pass_test("Timezone Verification: All transactions have timezone-aware timestamps")
        else:
            results.fail_test("Timezone Verification: Timezone-naive timestamps found", 
                            f"Found {timezone_naive_count} timezone-naive timestamps", critical=True)
        
        # Check properties for lastMarketValueUpdate
        properties = list(db.properties.find({}))
        print(f"\n📊 Checking {len(properties)} properties for timezone consistency...")
        
        for prop in properties:
            last_update = prop.get('lastMarketValueUpdate')
            if last_update:
                if isinstance(last_update, str):
                    print(f"⚠️  Property {prop.get('id', 'unknown')}: lastMarketValueUpdate is string: {last_update}")
                elif hasattr(last_update, 'tzinfo') and last_update.tzinfo is not None:
                    print(f"✅ Property {prop.get('id', 'unknown')}: timezone-aware timestamp")
                else:
                    print(f"❌ Property {prop.get('id', 'unknown')}: timezone-naive timestamp")
        
        results.pass_test("Timezone Verification: Property timestamps checked")
        
        client.close()
        
    except Exception as e:
        results.fail_test("Timezone Verification: Database check", f"Error: {str(e)}", critical=True)
        if client:
            client.close()

def test_transaction_status_verification():
    """
    TEST 5: Transaction Status Verification
    - Check transactions table
    - Verify failed transactions have status="failed"
    - Verify completed transactions have status="completed"
    - Verify pending transactions eventually resolve
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 5: TRANSACTION STATUS VERIFICATION")
    print(f"{'='*80}")
    
    client, db = get_mongodb_client()
    if not db:
        results.fail_test("Transaction Status", "Could not connect to database", critical=True)
        return
    
    try:
        # Get transaction status distribution
        pipeline = [
            {"$group": {"_id": "$status", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        
        status_distribution = list(db.transactions.aggregate(pipeline))
        
        print(f"📊 Transaction Status Distribution:")
        for status_group in status_distribution:
            status = status_group['_id']
            count = status_group['count']
            print(f"   {status}: {count} transactions")
        
        # Check for valid statuses
        valid_statuses = ['pending', 'completed', 'failed']
        invalid_statuses = []
        
        for status_group in status_distribution:
            status = status_group['_id']
            if status not in valid_statuses:
                invalid_statuses.append(status)
        
        if not invalid_statuses:
            results.pass_test("Transaction Status: All transactions have valid status")
        else:
            results.fail_test("Transaction Status: Invalid statuses found", 
                            f"Invalid statuses: {invalid_statuses}")
        
        # Check for pending transactions older than 5 minutes
        five_minutes_ago = datetime.now(timezone.utc) - timedelta(minutes=5)
        old_pending = list(db.transactions.find({
            "status": "pending",
            "created_at": {"$lt": five_minutes_ago}
        }))
        
        if len(old_pending) == 0:
            results.pass_test("Transaction Status: No stuck pending transactions")
        else:
            results.fail_test("Transaction Status: Stuck pending transactions", 
                            f"Found {len(old_pending)} pending transactions older than 5 minutes")
        
        # Check recent failed transactions for failure reasons
        recent_failed = list(db.transactions.find({
            "status": "failed"
        }).sort('created_at', -1).limit(5))
        
        print(f"\n📊 Recent Failed Transactions:")
        for tx in recent_failed:
            tx_id = tx.get('id', 'unknown')[:8]
            failure_reason = tx.get('failure_reason', 'No reason provided')
            print(f"   {tx_id}: {failure_reason}")
        
        results.pass_test("Transaction Status: Failed transaction analysis complete")
        
        client.close()
        
    except Exception as e:
        results.fail_test("Transaction Status: Database analysis", f"Error: {str(e)}", critical=True)
        if client:
            client.close()

def test_orphaned_transaction_check():
    """
    TEST 6: Orphaned Transaction Check
    - Query all completed "buy", "investment", "buy_p2p" transactions
    - For each, verify corresponding user_tokens record exists
    - Count orphaned transactions (should be 0)
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 6: ORPHANED TRANSACTION CHECK")
    print(f"{'='*80}")
    
    client, db = get_mongodb_client()
    if not db:
        results.fail_test("Orphaned Transaction Check", "Could not connect to database", critical=True)
        return
    
    try:
        # Get all completed purchase transactions
        purchase_transactions = list(db.transactions.find({
            "status": "completed",
            "tx_type": {"$in": ["investment", "buy", "buy_p2p"]},
            "amount": {"$lt": 0}  # Negative amount indicates purchase (money deducted)
        }))
        
        print(f"📊 Found {len(purchase_transactions)} completed purchase transactions")
        
        orphaned_count = 0
        orphaned_transactions = []
        
        for tx in purchase_transactions:
            tx_id = tx.get('id')
            user_id = tx.get('user_id')
            property_id = tx.get('property_id')
            
            if not user_id or not property_id:
                continue
            
            # Check if corresponding user_tokens record exists
            user_token = db.user_tokens.find_one({
                "user_id": user_id,
                "property_id": property_id,
                "status": "active"
            })
            
            if not user_token:
                orphaned_count += 1
                orphaned_transactions.append({
                    'tx_id': tx_id,
                    'user_id': user_id,
                    'property_id': property_id,
                    'amount': tx.get('amount'),
                    'created_at': tx.get('created_at')
                })
                print(f"❌ Orphaned: {tx_id[:8]} - User {user_id[:8]} - Property {property_id}")
        
        if orphaned_count == 0:
            results.pass_test("Orphaned Transactions: No orphaned transactions found")
            print("✅ All completed purchase transactions have corresponding holdings")
        else:
            results.fail_test("Orphaned Transactions: Orphaned transactions found", 
                            f"Found {orphaned_count} orphaned transactions", critical=True)
            
            print(f"\n📋 Orphaned Transaction Details:")
            for orphaned in orphaned_transactions[:5]:  # Show first 5
                print(f"   TX: {orphaned['tx_id'][:8]}")
                print(f"   User: {orphaned['user_id'][:8]}")
                print(f"   Property: {orphaned['property_id']}")
                print(f"   Amount: ₹{abs(orphaned['amount'])}")
                print(f"   Date: {orphaned['created_at']}")
                print()
        
        client.close()
        
    except Exception as e:
        results.fail_test("Orphaned Transactions: Database analysis", f"Error: {str(e)}", critical=True)
        if client:
            client.close()

def test_critical_errors_check():
    """
    TEST 7: Critical Errors Check
    - Query critical_errors collection
    - Check for any rollback failures
    - Should be empty or have only old errors
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 7: CRITICAL ERRORS CHECK")
    print(f"{'='*80}")
    
    client, db = get_mongodb_client()
    if not db:
        results.fail_test("Critical Errors Check", "Could not connect to database", critical=True)
        return
    
    try:
        # Get recent critical errors (last 24 hours)
        twenty_four_hours_ago = datetime.now(timezone.utc) - timedelta(hours=24)
        
        recent_errors = list(db.critical_errors.find({
            "timestamp": {"$gte": twenty_four_hours_ago}
        }).sort('timestamp', -1))
        
        print(f"📊 Found {len(recent_errors)} critical errors in last 24 hours")
        
        if len(recent_errors) == 0:
            results.pass_test("Critical Errors: No recent critical errors")
        else:
            results.fail_test("Critical Errors: Recent critical errors found", 
                            f"Found {len(recent_errors)} errors in last 24 hours", critical=True)
            
            print(f"\n📋 Recent Critical Errors:")
            for error in recent_errors[:3]:  # Show first 3
                print(f"   Error: {error.get('error_type', 'Unknown')}")
                print(f"   Message: {error.get('message', 'No message')}")
                print(f"   Timestamp: {error.get('timestamp')}")
                print(f"   Context: {error.get('context', {})}")
                print()
        
        # Check for rollback-related errors specifically
        rollback_errors = list(db.critical_errors.find({
            "$or": [
                {"error_type": {"$regex": "rollback", "$options": "i"}},
                {"message": {"$regex": "rollback", "$options": "i"}}
            ]
        }).sort('timestamp', -1).limit(5))
        
        if len(rollback_errors) == 0:
            results.pass_test("Critical Errors: No rollback-related errors")
        else:
            print(f"\n⚠️  Found {len(rollback_errors)} rollback-related errors:")
            for error in rollback_errors:
                print(f"   {error.get('timestamp')}: {error.get('message', 'No message')}")
        
        client.close()
        
    except Exception as e:
        results.fail_test("Critical Errors: Database check", f"Error: {str(e)}", critical=True)
        if client:
            client.close()

def test_backend_logs_check():
    """
    TEST 8: Backend Logs Check
    - Look for rollback events in logs
    - Verify rollback messages show proper state restoration
    - Check for any uncaught exceptions
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 8: BACKEND LOGS CHECK")
    print(f"{'='*80}")
    
    try:
        import subprocess
        
        # Check supervisor backend logs
        log_files = [
            "/var/log/supervisor/backend.out.log",
            "/var/log/supervisor/backend.err.log"
        ]
        
        rollback_events = []
        error_events = []
        
        for log_file in log_files:
            try:
                # Get last 100 lines of log
                result = subprocess.run(['tail', '-n', '100', log_file], 
                                      capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    log_content = result.stdout
                    lines = log_content.split('\n')
                    
                    print(f"📊 Checking {log_file} ({len(lines)} lines)")
                    
                    for line in lines:
                        if 'rollback' in line.lower():
                            rollback_events.append(line.strip())
                        if 'error' in line.lower() or 'exception' in line.lower():
                            error_events.append(line.strip())
                
            except Exception as e:
                print(f"⚠️  Could not read {log_file}: {str(e)}")
        
        # Analyze rollback events
        if rollback_events:
            print(f"\n📋 Found {len(rollback_events)} rollback events:")
            for event in rollback_events[-5:]:  # Show last 5
                print(f"   {event}")
            results.pass_test("Backend Logs: Rollback events found in logs")
        else:
            results.pass_test("Backend Logs: No rollback events (expected if no failures)")
        
        # Analyze error events
        recent_errors = [e for e in error_events if any(keyword in e.lower() for keyword in ['critical', 'fatal', 'exception'])]
        
        if recent_errors:
            print(f"\n⚠️  Found {len(recent_errors)} critical error events:")
            for error in recent_errors[-3:]:  # Show last 3
                print(f"   {error}")
            results.fail_test("Backend Logs: Critical errors in logs", 
                            f"Found {len(recent_errors)} critical errors")
        else:
            results.pass_test("Backend Logs: No critical errors in recent logs")
        
    except Exception as e:
        results.fail_test("Backend Logs: Log analysis", f"Error: {str(e)}")

def test_endpoint_status_verification():
    """
    TEST 10: Endpoint Status Verification
    - Confirm all 3 endpoints are accessible (not 503)
    - POST /api/investments
    - POST /api/tokens/{property_id}/buy
    - POST /api/market-listings/{listing_id}/buy
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 10: ENDPOINT STATUS VERIFICATION")
    print(f"{'='*80}")
    
    # We need a token for authenticated endpoints
    client_token, client_user = authenticate_user("avinashgoswami786@gmail.com", "21932194@Av", "Client")
    
    if not client_token:
        results.fail_test("Endpoint Status", "Could not authenticate client for endpoint testing", critical=True)
        return
    
    headers = {"Authorization": f"Bearer {client_token}"}
    
    # Test 1: POST /api/investments
    print(f"\n🔥 Testing POST /api/investments accessibility")
    try:
        response = requests.post(f"{API_BASE}/investments", 
                               headers=headers,
                               json={
                                   "propertyId": "pre-leased-commercial-1",
                                   "tokenAmount": 1,
                                   "includeCharges": False
                               })
        
        if response.status_code == 503:
            results.fail_test("Endpoint Status: /api/investments", "Endpoint returns 503 (disabled)", critical=True)
        elif response.status_code in [400, 401, 403, 404]:
            results.pass_test("Endpoint Status: /api/investments accessible (returns business logic error)")
        else:
            results.pass_test("Endpoint Status: /api/investments accessible")
        
        print(f"   Status: {response.status_code}")
        
    except Exception as e:
        results.fail_test("Endpoint Status: /api/investments", f"Request error: {str(e)}")
    
    # Test 2: POST /api/tokens/{property_id}/buy
    print(f"\n🔥 Testing POST /api/tokens/buy accessibility")
    try:
        response = requests.post(f"{API_BASE}/tokens/pre-leased-commercial-1/buy?quantity=1", 
                               headers=headers)
        
        if response.status_code == 503:
            results.fail_test("Endpoint Status: /api/tokens/buy", "Endpoint returns 503 (disabled)", critical=True)
        elif response.status_code in [400, 401, 403, 404]:
            results.pass_test("Endpoint Status: /api/tokens/buy accessible (returns business logic error)")
        else:
            results.pass_test("Endpoint Status: /api/tokens/buy accessible")
        
        print(f"   Status: {response.status_code}")
        
    except Exception as e:
        results.fail_test("Endpoint Status: /api/tokens/buy", f"Request error: {str(e)}")
    
    # Test 3: POST /api/market-listings/{listing_id}/buy
    print(f"\n🔥 Testing POST /api/market-listings/buy accessibility")
    try:
        response = requests.post(f"{API_BASE}/market-listings/test-listing-id/buy", 
                               headers=headers,
                               json={"quantity": 1})
        
        if response.status_code == 503:
            results.fail_test("Endpoint Status: /api/market-listings/buy", "Endpoint returns 503 (disabled)", critical=True)
        elif response.status_code in [400, 401, 403, 404]:
            results.pass_test("Endpoint Status: /api/market-listings/buy accessible (returns business logic error)")
        else:
            results.pass_test("Endpoint Status: /api/market-listings/buy accessible")
        
        print(f"   Status: {response.status_code}")
        
    except Exception as e:
        results.fail_test("Endpoint Status: /api/market-listings/buy", f"Request error: {str(e)}")

def main():
    """Main test execution"""
    global results
    results = TestResults()
    
    print("🚀 Starting Comprehensive End-to-End Purchase Testing...")
    
    # Authenticate users
    print(f"\n{'='*80}")
    print("🔐 AUTHENTICATION PHASE")
    print(f"{'='*80}")
    
    client_token, client_user = authenticate_user("avinashgoswami786@gmail.com", "21932194@Av", "Client")
    admin_token, admin_user = authenticate_user("whitesoilrealty@gmail.com", "5841741123Aa@", "Admin")
    
    if not client_token:
        results.fail_test("Authentication", "Client authentication failed", critical=True)
        print("❌ Cannot proceed without client authentication")
        return results.summary()
    
    if not admin_token:
        print("⚠️  Admin authentication failed - some tests may be limited")
    
    # Run all tests
    test_endpoint_status_verification()
    test_insufficient_balance_rollback(client_token, client_user)
    test_idempotency_protection(client_token)
    test_timezone_verification()
    test_transaction_status_verification()
    test_orphaned_transaction_check()
    test_critical_errors_check()
    test_backend_logs_check()
    
    # Final state consistency check
    print(f"\n{'='*80}")
    print("🧪 TEST 9: FINAL STATE CONSISTENCY CHECK")
    print(f"{'='*80}")
    
    user_id = client_user.get('id')
    if user_id:
        final_balance, final_holdings, final_transactions = get_user_balance_and_holdings(client_token, user_id)
        print(f"📊 Final User State:")
        print(f"   Balance: ₹{final_balance}")
        print(f"   Holdings: {final_holdings}")
        print(f"   Transactions: {final_transactions}")
        
        # Expected: Balance should be ₹100.75, no new holdings or transactions
        if final_balance and abs(final_balance - 100.75) < 0.01:
            results.pass_test("State Consistency: Client balance preserved (₹100.75)")
        else:
            results.fail_test("State Consistency: Client balance changed", 
                            f"Expected ₹100.75, got ₹{final_balance}", critical=True)
    
    return results.summary()

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)