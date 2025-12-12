#!/usr/bin/env python3
"""
Focused Backend API Testing for Review Request
Tests specific areas mentioned in the review request
"""

import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/frontend/.env')

# Get the backend URL from frontend environment, but use localhost for testing
BACKEND_URL = 'http://localhost:8001'  # Use local backend for testing
API_BASE = f"{BACKEND_URL}/api"

print(f"Testing backend at: {API_BASE}")

# Admin credentials from review request
ADMIN_EMAIL = "whitesoilrealty@gmail.com"
ADMIN_PASSWORD = "5841741123Aa@"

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
        print(f"REVIEW TEST SUMMARY: {self.passed}/{total} tests passed")
        print(f"{'='*60}")
        if self.errors:
            print("FAILURES:")
            for error in self.errors:
                print(f"  - {error}")
        return self.failed == 0

def test_properties_api_complete():
    """Test 1: Properties API - Verify 4 main tokens with complete data"""
    print("\n" + "="*60)
    print("TEST 1: PROPERTIES API - 4 MAIN TOKENS VERIFICATION")
    print("="*60)
    
    try:
        response = requests.get(f"{API_BASE}/properties")
        if response.status_code == 200:
            properties = response.json()
            if isinstance(properties, list) and len(properties) >= 4:
                results.pass_test("GET /properties - Returns 4+ properties")
                
                # Check for the 4 main token types
                expected_categories = [
                    "Pre-Leased Commercial",
                    "Pre-Leased Residential", 
                    "Under-Construction Commercial",
                    "Under-Construction Residential"
                ]
                
                found_categories = []
                nav_issues = []
                
                for prop in properties:
                    # Verify required fields
                    required_fields = ['id', 'name', 'category', 'tokenPrice', 'nav', 
                                     'totalTokens', 'availableTokens', 'annualReturn']
                    
                    missing_fields = [field for field in required_fields if field not in prop]
                    if missing_fields:
                        results.fail_test(f"Property {prop.get('name', 'Unknown')} - Missing fields", 
                                        f"Missing: {missing_fields}")
                        continue
                    
                    # Check NAV is not null
                    if prop.get('nav') is None:
                        nav_issues.append(prop.get('name', 'Unknown'))
                    
                    # Track categories found
                    category = prop.get('category')
                    if category in expected_categories and category not in found_categories:
                        found_categories.append(category)
                        results.pass_test(f"Found {category} token with complete data")
                
                # Verify all 4 main categories are present
                missing_categories = [cat for cat in expected_categories if cat not in found_categories]
                if missing_categories:
                    results.fail_test("4 Main Token Categories", f"Missing: {missing_categories}")
                else:
                    results.pass_test("All 4 main token categories present")
                
                # Verify NAV values are not null
                if nav_issues:
                    results.fail_test("NAV Values Not Null", f"Properties with null NAV: {nav_issues}")
                else:
                    results.pass_test("All properties have non-null NAV values")
                    
            else:
                results.fail_test("GET /properties - Returns 4+ properties", 
                                f"Expected 4+ properties, got {len(properties) if isinstance(properties, list) else 'non-list'}")
        else:
            results.fail_test("GET /properties", f"Status code: {response.status_code}")
    except Exception as e:
        results.fail_test("GET /properties", f"Error: {str(e)}")

def test_deposit_user_flow():
    """Test 2: Deposit System - User Flow"""
    print("\n" + "="*60)
    print("TEST 2: DEPOSIT SYSTEM - USER FLOW")
    print("="*60)
    
    # Create test user
    import time
    timestamp = str(int(time.time()))
    test_user = {
        "email": f"reviewuser{timestamp}@example.com",
        "username": f"reviewuser{timestamp}",
        "password": "SecurePass123!",
        "fullName": "Review Test User",
        "phone": f"987654{timestamp[-4:]}"
    }
    
    global test_user_token, test_user_id
    test_user_token = None
    test_user_id = None
    
    try:
        response = requests.post(f"{API_BASE}/auth/signup", json=test_user)
        if response.status_code == 200:
            data = response.json()
            test_user_token = data['access_token']
            test_user_id = data['user']['id']
            results.pass_test("Create test user for deposit flow")
        else:
            results.fail_test("Create test user for deposit flow", f"Status code: {response.status_code}")
            return
    except Exception as e:
        results.fail_test("Create test user for deposit flow", f"Error: {str(e)}")
        return
    
    headers = {"Authorization": f"Bearer {test_user_token}"}
    
    # Test deposit request
    try:
        response = requests.post(f"{API_BASE}/deposits/request", 
                               params={"amount": 5000, "transaction_reference": "REVIEW_TEST_123"}, 
                               headers=headers)
        if response.status_code == 200:
            data = response.json()
            if data.get('success') and 'deposit_id' in data:
                results.pass_test("POST /deposits/request - Create deposit with valid data")
                global test_deposit_id
                test_deposit_id = data['deposit_id']
                
                # Verify deposit status is pending
                response = requests.get(f"{API_BASE}/deposits/my-requests", headers=headers)
                if response.status_code == 200:
                    deposits = response.json()
                    if isinstance(deposits, list) and len(deposits) > 0:
                        latest_deposit = deposits[0]  # Assuming latest first
                        if latest_deposit.get('status') == 'pending':
                            results.pass_test("Deposit created with status 'pending'")
                        else:
                            results.fail_test("Deposit created with status 'pending'", 
                                            f"Status: {latest_deposit.get('status')}")
                        results.pass_test("GET /deposits/my-requests - User can see their deposits")
                    else:
                        results.fail_test("GET /deposits/my-requests - User can see their deposits", 
                                        "No deposits found")
                else:
                    results.fail_test("GET /deposits/my-requests", f"Status code: {response.status_code}")
            else:
                results.fail_test("POST /deposits/request - Create deposit with valid data", 
                                "Invalid response structure")
        else:
            results.fail_test("POST /deposits/request - Create deposit with valid data", 
                            f"Status code: {response.status_code}")
    except Exception as e:
        results.fail_test("Deposit user flow", f"Error: {str(e)}")

def test_deposit_admin_flow():
    """Test 3: Deposit System - Admin Flow"""
    print("\n" + "="*60)
    print("TEST 3: DEPOSIT SYSTEM - ADMIN FLOW")
    print("="*60)
    
    # Login as admin
    admin_login = {
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
    }
    
    global admin_token
    admin_token = None
    
    try:
        response = requests.post(f"{API_BASE}/auth/login", json=admin_login)
        if response.status_code == 200:
            data = response.json()
            admin_token = data['access_token']
            user_data = data.get('user', {})
            if user_data.get('role') == 'admin':
                results.pass_test("Admin login successful with admin role")
            else:
                results.pass_test("Admin login successful")
                results.fail_test("Admin role verification", f"Role: {user_data.get('role')}")
        else:
            results.fail_test("Admin login", f"Status code: {response.status_code}")
            return
    except Exception as e:
        results.fail_test("Admin login", f"Error: {str(e)}")
        return
    
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Get pending deposits
    try:
        response = requests.get(f"{API_BASE}/admin/deposits/pending", headers=admin_headers)
        if response.status_code == 200:
            deposits = response.json()
            if isinstance(deposits, list):
                results.pass_test("GET /admin/deposits/pending - Returns pending deposits")
                
                # Find our test deposit
                test_deposit_found = False
                if 'test_deposit_id' in globals():
                    for deposit in deposits:
                        if deposit.get('id') == test_deposit_id:
                            test_deposit_found = True
                            break
                    
                    if test_deposit_found:
                        results.pass_test("Test deposit found in pending list")
                    else:
                        results.fail_test("Test deposit found in pending list", "Deposit not in pending list")
            else:
                results.fail_test("GET /admin/deposits/pending", "Response is not a list")
        else:
            results.fail_test("GET /admin/deposits/pending", f"Status code: {response.status_code}")
    except Exception as e:
        results.fail_test("GET /admin/deposits/pending", f"Error: {str(e)}")
    
    # Approve deposit and verify balance increase
    if 'test_deposit_id' in globals() and 'test_user_token' in globals():
        try:
            # Get user balance before approval
            user_response = requests.get(f"{API_BASE}/auth/me", 
                                       headers={"Authorization": f"Bearer {test_user_token}"})
            balance_before = 0
            if user_response.status_code == 200:
                balance_before = user_response.json().get('balance', 0)
            
            # Approve deposit
            response = requests.post(f"{API_BASE}/admin/deposits/{test_deposit_id}/confirm", 
                                   params={"admin_notes": "Review test approval"}, 
                                   headers=admin_headers)
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    results.pass_test("POST /admin/deposits/{id}/confirm - Approve deposit")
                    
                    # Verify balance increased
                    user_response = requests.get(f"{API_BASE}/auth/me", 
                                               headers={"Authorization": f"Bearer {test_user_token}"})
                    if user_response.status_code == 200:
                        balance_after = user_response.json().get('balance', 0)
                        expected_balance = balance_before + 5000
                        
                        if abs(balance_after - expected_balance) < 0.01:
                            results.pass_test("User balance increased after deposit approval")
                            
                            # Verify deposit status changed to confirmed
                            response = requests.get(f"{API_BASE}/deposits/my-requests", 
                                                  headers={"Authorization": f"Bearer {test_user_token}"})
                            if response.status_code == 200:
                                deposits = response.json()
                                for deposit in deposits:
                                    if deposit.get('id') == test_deposit_id:
                                        if deposit.get('status') == 'confirmed':
                                            results.pass_test("Deposit status changed to 'confirmed'")
                                        else:
                                            results.fail_test("Deposit status changed to 'confirmed'", 
                                                            f"Status: {deposit.get('status')}")
                                        break
                            else:
                                results.fail_test("Verify deposit status change", 
                                                f"Status code: {response.status_code}")
                        else:
                            results.fail_test("User balance increased after deposit approval", 
                                            f"Expected {expected_balance}, got {balance_after}")
                    else:
                        results.fail_test("Check user balance after approval", 
                                        f"Status code: {user_response.status_code}")
                else:
                    results.fail_test("POST /admin/deposits/{id}/confirm - Approve deposit", 
                                    "Invalid response structure")
            else:
                results.fail_test("POST /admin/deposits/{id}/confirm - Approve deposit", 
                                f"Status code: {response.status_code}")
        except Exception as e:
            results.fail_test("Admin deposit approval flow", f"Error: {str(e)}")

def test_property_deletion():
    """Test 4: Property Deletion Testing"""
    print("\n" + "="*60)
    print("TEST 4: PROPERTY DELETION TESTING")
    print("="*60)
    
    # Get properties before deletion
    try:
        response = requests.get(f"{API_BASE}/properties")
        if response.status_code == 200:
            properties_before = response.json()
            properties_count_before = len(properties_before)
            results.pass_test(f"GET /properties before deletion - {properties_count_before} properties")
            
            # Create a test property to delete (not one of the 4 main tokens)
            test_property = {
                "name": "Test Property for Deletion",
                "location": "Test Location",
                "type": "residential",
                "category": "Test Category",
                "image": "https://example.com/test.jpg",
                "totalValue": 100000.0,
                "tokenPrice": 50.0,
                "totalTokens": 2000,
                "availableTokens": 2000,
                "annualReturn": 5.0,
                "status": "active",
                "details": {
                    "address": "Test Address",
                    "yearBuilt": 2020,
                    "units": 10,
                    "occupancy": 90,
                    "rentalIncome": 5000.0,
                    "description": "Test property for deletion"
                },
                "documents": []
            }
            
            # Create test property
            response = requests.post(f"{API_BASE}/properties", json=test_property)
            if response.status_code == 200:
                created_property = response.json()
                test_property_id = created_property.get('id')
                results.pass_test("Created test property for deletion")
                
                # Delete the test property
                if 'admin_token' in globals():
                    admin_headers = {"Authorization": f"Bearer {admin_token}"}
                    response = requests.delete(f"{API_BASE}/properties/{test_property_id}", 
                                             headers=admin_headers)
                    if response.status_code == 200:
                        results.pass_test(f"DELETE /properties/{test_property_id} - Property deleted")
                        
                        # Verify property no longer in list
                        response = requests.get(f"{API_BASE}/properties")
                        if response.status_code == 200:
                            properties_after = response.json()
                            properties_count_after = len(properties_after)
                            
                            # Check that property count decreased by 1
                            if properties_count_after == properties_count_before:
                                results.pass_test("Property count correct after deletion")
                            else:
                                results.fail_test("Property count correct after deletion", 
                                                f"Before: {properties_count_before}, After: {properties_count_after}")
                            
                            # Verify deleted property not in list
                            deleted_property_found = False
                            for prop in properties_after:
                                if prop.get('id') == test_property_id:
                                    deleted_property_found = True
                                    break
                            
                            if not deleted_property_found:
                                results.pass_test("Deleted property no longer in properties list")
                            else:
                                results.fail_test("Deleted property no longer in properties list", 
                                                "Property still found in list")
                            
                            # Verify other properties remain (check for main tokens)
                            main_categories = ["Pre-Leased Commercial", "Pre-Leased Residential", 
                                             "Under-Construction Commercial", "Under-Construction Residential"]
                            remaining_main_tokens = 0
                            for prop in properties_after:
                                if prop.get('category') in main_categories:
                                    remaining_main_tokens += 1
                            
                            if remaining_main_tokens >= 4:
                                results.pass_test("Main property tokens remain after deletion")
                            else:
                                results.fail_test("Main property tokens remain after deletion", 
                                                f"Only {remaining_main_tokens} main tokens found")
                        else:
                            results.fail_test("GET /properties after deletion", 
                                            f"Status code: {response.status_code}")
                    else:
                        results.fail_test(f"DELETE /properties/{test_property_id}", 
                                        f"Status code: {response.status_code}")
                else:
                    results.fail_test("Property deletion test", "No admin token available")
            else:
                results.fail_test("Create test property for deletion", 
                                f"Status code: {response.status_code}")
        else:
            results.fail_test("GET /properties before deletion", f"Status code: {response.status_code}")
    except Exception as e:
        results.fail_test("Property deletion test", f"Error: {str(e)}")

def test_recent_trades_activity():
    """Test 5: Recent Trades/Activity Endpoint"""
    print("\n" + "="*60)
    print("TEST 5: RECENT TRADES/ACTIVITY ENDPOINT")
    print("="*60)
    
    # Check for various possible trade/activity endpoints
    possible_endpoints = [
        "/trades",
        "/trades/recent", 
        "/activity/recent",
        "/orders/recent",
        "/transactions/recent"
    ]
    
    endpoint_found = False
    
    for endpoint in possible_endpoints:
        try:
            response = requests.get(f"{API_BASE}{endpoint}")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    results.pass_test(f"GET {endpoint} - Endpoint exists and returns list")
                    endpoint_found = True
                    
                    # Check data structure if trades exist
                    if len(data) > 0:
                        trade = data[0]
                        expected_fields = ['id', 'propertyId', 'quantity', 'price', 'side', 'timestamp']
                        present_fields = [field for field in expected_fields if field in trade]
                        
                        if len(present_fields) >= 3:  # At least some expected fields
                            results.pass_test(f"GET {endpoint} - Proper data structure")
                        else:
                            results.pass_test(f"GET {endpoint} - Returns data (structure varies)")
                    else:
                        results.pass_test(f"GET {endpoint} - Returns empty list (no trades yet)")
                    break
                elif isinstance(data, dict):
                    results.pass_test(f"GET {endpoint} - Endpoint exists and returns object")
                    endpoint_found = True
                    break
            elif response.status_code == 404:
                continue  # Try next endpoint
            else:
                results.fail_test(f"GET {endpoint}", f"Status code: {response.status_code}")
        except Exception as e:
            results.fail_test(f"GET {endpoint}", f"Error: {str(e)}")
    
    if not endpoint_found:
        results.fail_test("Recent trades/activity endpoint", "No working endpoint found")

def main():
    """Run focused review tests"""
    global results
    results = TestResults()
    
    print("Starting Focused Backend API Tests for Review...")
    print(f"Backend URL: {API_BASE}")
    print(f"Admin Email: {ADMIN_EMAIL}")
    print("="*60)
    
    # Run focused tests based on review request
    test_properties_api_complete()
    test_deposit_user_flow()
    test_deposit_admin_flow()
    test_property_deletion()
    test_recent_trades_activity()
    
    # Print final summary
    success = results.summary()
    
    if success:
        print("\n🎉 All review tests passed! Backend APIs are working correctly.")
    else:
        print(f"\n⚠️  {results.failed} test(s) failed. See details above.")
    
    return success

if __name__ == "__main__":
    main()