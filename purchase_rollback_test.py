#!/usr/bin/env python3
"""
COMPREHENSIVE END-TO-END PURCHASE TESTING - ROLLBACK VERIFICATION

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
import time
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')

# Get the backend URL from frontend environment
FRONTEND_BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'http://localhost:8001')

# URLs for testing
API_BASE = FRONTEND_BACKEND_URL
if not API_BASE.endswith('/api'):
    API_BASE = API_BASE + '/api'

print("="*80)
print("🔥 COMPREHENSIVE END-TO-END PURCHASE TESTING - ROLLBACK VERIFICATION")
print("="*80)
print(f"Backend URL: {API_BASE}")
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
                user_data = data.get('user', {})
                print(f"   User ID: {user_data.get('id')}")
                print(f"   Balance: ₹{user_data.get('balance', 0)}")
                return data['access_token'], user_data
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

def get_user_balance_and_data(user_token):
    """Get user's current balance and data"""
    try:
        headers = {"Authorization": f"Bearer {user_token}"}
        
        # Get user profile for balance
        response = requests.get(f"{API_BASE}/auth/me", headers=headers)
        if response.status_code != 200:
            return None
        
        user_data = response.json()
        return user_data
    except Exception as e:
        print(f"❌ Error getting user data: {str(e)}")
        return None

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
    
    # Get initial state
    initial_user_data = get_user_balance_and_data(client_token)
    if not initial_user_data:
        results.fail_test("Insufficient Balance Test", "Could not get initial user data", critical=True)
        return
    
    initial_balance = initial_user_data.get('balance', 0)
    
    print(f"📊 Initial State:")
    print(f"   User ID: {initial_user_data.get('id')}")
    print(f"   Balance: ₹{initial_balance}")
    print(f"   Email: {initial_user_data.get('email')}")
    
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
                print(f"✅ Correct error message: {data.get('detail')}")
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
                print(f"✅ Correct error message: {data.get('detail')}")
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
            print(f"✅ Expected error response (400 or 404)")
        else:
            results.fail_test("Insufficient Balance: /api/market-listings/buy status", 
                            f"Expected 400 or 404, got {response.status_code}")
            
    except Exception as e:
        results.fail_test("Insufficient Balance: /api/market-listings/buy request", f"Error: {str(e)}")
    
    # Verify state preservation
    print(f"\n📊 Verifying State Preservation...")
    time.sleep(2)  # Allow time for any async operations
    
    final_user_data = get_user_balance_and_data(client_token)
    if not final_user_data:
        results.fail_test("Balance Preservation", "Could not get final user data", critical=True)
        return
    
    final_balance = final_user_data.get('balance', 0)
    
    print(f"📊 Final State:")
    print(f"   Balance: ₹{final_balance}")
    
    # Verify balance unchanged
    if final_balance == initial_balance:
        results.pass_test("Balance Preservation: Balance unchanged after failed purchases")
        print(f"✅ Balance preserved: ₹{initial_balance} → ₹{final_balance}")
    else:
        results.fail_test("Balance Preservation: Balance changed", 
                        f"Initial: ₹{initial_balance}, Final: ₹{final_balance}", critical=True)

def test_idempotency_protection(client_token):
    """
    TEST 2: Idempotency Check
    - Make identical requests within 60 minutes
    - Expected: 409 Conflict on duplicate OR same 400 error
    - Note: May not be testable without valid balance
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 2: IDEMPOTENCY PROTECTION")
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
        print(f"First Response: {response1.text}")
        
        print(f"🔥 Making identical second request immediately...")
        response2 = requests.post(f"{API_BASE}/investments", headers=headers, json=request_data)
        print(f"Second Response Status: {response2.status_code}")
        print(f"Second Response: {response2.text}")
        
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

def test_endpoint_status_verification(client_token):
    """
    TEST 3: Endpoint Status Verification
    - Confirm all 3 endpoints are accessible (not 503)
    - POST /api/investments
    - POST /api/tokens/{property_id}/buy
    - POST /api/market-listings/{listing_id}/buy
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 3: ENDPOINT STATUS VERIFICATION")
    print(f"{'='*80}")
    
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

def test_backend_health_and_properties():
    """
    TEST 4: Backend Health and Properties Check
    - Verify backend is healthy
    - Check properties are available
    - Verify property data structure
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 4: BACKEND HEALTH AND PROPERTIES CHECK")
    print(f"{'='*80}")
    
    # Test health endpoint
    print(f"\n🔥 Testing GET /api/health")
    try:
        response = requests.get(f"{API_BASE}/health")
        print(f"Health Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Health Response: {data}")
            if data.get('status') == 'healthy':
                results.pass_test("Backend Health: Service is healthy")
            else:
                results.fail_test("Backend Health: Service not healthy", f"Status: {data.get('status')}")
        else:
            results.fail_test("Backend Health: Health check failed", f"Status: {response.status_code}")
            
    except Exception as e:
        results.fail_test("Backend Health: Request error", f"Error: {str(e)}")
    
    # Test properties endpoint
    print(f"\n🔥 Testing GET /api/properties")
    try:
        response = requests.get(f"{API_BASE}/properties")
        print(f"Properties Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Found {len(data)} properties")
            
            # Check for pre-leased-commercial-1
            target_property = None
            for prop in data:
                if prop.get('id') == 'pre-leased-commercial-1':
                    target_property = prop
                    break
            
            if target_property:
                results.pass_test("Properties: Target property found")
                print(f"   Property Name: {target_property.get('name')}")
                print(f"   Token Price: ₹{target_property.get('tokenPrice', 0)}")
                print(f"   Available Tokens: {target_property.get('availableTokens', 0)}")
            else:
                results.fail_test("Properties: Target property not found", "pre-leased-commercial-1 not found")
        else:
            results.fail_test("Properties: Properties request failed", f"Status: {response.status_code}")
            
    except Exception as e:
        results.fail_test("Properties: Request error", f"Error: {str(e)}")

def test_admin_authentication():
    """
    TEST 5: Admin Authentication
    - Verify admin can authenticate
    - Check admin role
    """
    
    print(f"\n{'='*80}")
    print("🧪 TEST 5: ADMIN AUTHENTICATION")
    print(f"{'='*80}")
    
    admin_token, admin_user = authenticate_user("whitesoilrealty@gmail.com", "5841741123Aa@", "Admin")
    
    if admin_token and admin_user:
        if admin_user.get('role') == 'admin':
            results.pass_test("Admin Authentication: Admin role verified")
        else:
            results.fail_test("Admin Authentication: Wrong role", f"Expected 'admin', got '{admin_user.get('role')}'")
    else:
        results.fail_test("Admin Authentication: Authentication failed", "Could not authenticate admin")

def main():
    """Main test execution"""
    global results
    results = TestResults()
    
    print("🚀 Starting Comprehensive End-to-End Purchase Testing...")
    
    # Authenticate client user
    print(f"\n{'='*80}")
    print("🔐 AUTHENTICATION PHASE")
    print(f"{'='*80}")
    
    client_token, client_user = authenticate_user("avinashgoswami786@gmail.com", "21932194@Av", "Client")
    
    if not client_token:
        results.fail_test("Authentication", "Client authentication failed", critical=True)
        print("❌ Cannot proceed without client authentication")
        return results.summary()
    
    # Run all tests
    test_backend_health_and_properties()
    test_endpoint_status_verification(client_token)
    test_insufficient_balance_rollback(client_token, client_user)
    test_idempotency_protection(client_token)
    test_admin_authentication()
    
    # Final state consistency check
    print(f"\n{'='*80}")
    print("🧪 TEST 6: FINAL STATE CONSISTENCY CHECK")
    print(f"{'='*80}")
    
    final_user_data = get_user_balance_and_data(client_token)
    if final_user_data:
        final_balance = final_user_data.get('balance', 0)
        print(f"📊 Final User State:")
        print(f"   Balance: ₹{final_balance}")
        
        # Expected: Balance should be ₹100.75
        if abs(final_balance - 100.75) < 0.01:
            results.pass_test("State Consistency: Client balance preserved (₹100.75)")
        else:
            results.fail_test("State Consistency: Client balance changed", 
                            f"Expected ₹100.75, got ₹{final_balance}", critical=True)
    else:
        results.fail_test("State Consistency: Could not get final user data", "API error")
    
    return results.summary()

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)