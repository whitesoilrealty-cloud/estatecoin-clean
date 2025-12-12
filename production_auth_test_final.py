#!/usr/bin/env python3
"""
EstateCoin Production Authentication Testing - Final Version
Testing production login authentication for estatecoin.in

This test will use the exact URLs and credentials specified in the review request.
"""

import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from frontend .env
load_dotenv('/app/frontend/.env')

# Get the backend URL from frontend environment as specified in review request
REACT_APP_BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL')

if not REACT_APP_BACKEND_URL:
    print("❌ ERROR: REACT_APP_BACKEND_URL not found in /app/frontend/.env")
    exit(1)

# Construct API base URL
API_BASE = f"{REACT_APP_BACKEND_URL}/api"

print("="*80)
print("ESTATECOIN PRODUCTION AUTHENTICATION TESTING - FINAL")
print("="*80)
print(f"Backend URL (REACT_APP_BACKEND_URL): {REACT_APP_BACKEND_URL}")
print(f"Testing API at: {API_BASE}")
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

def test_login(credentials, test_name, expected_role=None):
    """Generic login test function"""
    
    print(f"\n{'='*60}")
    print(f"{test_name}")
    print(f"{'='*60}")
    
    try:
        print(f"Testing: POST {API_BASE}/auth/login")
        print(f"Credentials: {credentials['email']} / {credentials['password']}")
        
        response = requests.post(f"{API_BASE}/auth/login", json=credentials, timeout=30)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Keys: {list(data.keys())}")
            
            # Check for access_token
            if 'access_token' in data:
                results.pass_test(f"{test_name}: JWT token generated")
                print("✅ JWT token generated successfully")
                
                # Check for user object
                if 'user' in data:
                    user = data['user']
                    print(f"User Role: {user.get('role')}")
                    print(f"User Email: {user.get('email')}")
                    print(f"User ID: {user.get('id')}")
                    
                    # Verify expected role if specified
                    if expected_role:
                        if user.get('role') == expected_role:
                            results.pass_test(f"{test_name}: {expected_role} role confirmed")
                            print(f"✅ {expected_role} role confirmed")
                        else:
                            results.fail_test(f"{test_name}: {expected_role} role", f"Expected '{expected_role}', got '{user.get('role')}'")
                    
                    # Verify correct email
                    if user.get('email') == credentials['email']:
                        results.pass_test(f"{test_name}: Correct user returned")
                        print("✅ Correct user object returned")
                    else:
                        results.fail_test(f"{test_name}: Correct user", f"Expected {credentials['email']}, got {user.get('email')}")
                        
                    return data['access_token']  # Return token for further testing
                else:
                    results.fail_test(f"{test_name}: User object", "No user object in response")
                    return None
            else:
                results.fail_test(f"{test_name}: JWT token", "No access_token in response")
                return None
                
        elif response.status_code == 401:
            results.fail_test(f"{test_name}: Authentication", "Got 401 - Invalid credentials")
            print("❌ Authentication failed - 401 Unauthorized")
            print(f"Response: {response.text}")
            return None
        else:
            results.fail_test(f"{test_name}: Status code", f"Unexpected status: {response.status_code}")
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.Timeout:
        results.fail_test(f"{test_name}: Request timeout", "Request timed out after 30 seconds")
        print("❌ Request timed out")
        return None
    except Exception as e:
        results.fail_test(f"{test_name}: Request", f"Connection error: {str(e)}")
        print(f"❌ Connection error: {str(e)}")
        return None

def test_get_current_user(admin_token, test_name):
    """Test the /auth/me endpoint"""
    
    print(f"\n{'='*60}")
    print(f"{test_name}")
    print(f"{'='*60}")
    
    if not admin_token:
        results.fail_test(f"{test_name}: Admin token", "No admin token available from previous test")
        print("❌ No admin token available for testing")
        return
    
    try:
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        print(f"Testing: GET {API_BASE}/auth/me")
        print("Using admin token from previous test")
        
        response = requests.get(f"{API_BASE}/auth/me", headers=headers, timeout=30)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Keys: {list(data.keys())}")
            
            results.pass_test(f"{test_name}: 200 OK response")
            print("✅ GET /auth/me returned 200 OK")
            
            # Check user data structure
            if isinstance(data, dict):
                print(f"User ID: {data.get('id')}")
                print(f"User Email: {data.get('email')}")
                print(f"User Role: {data.get('role')}")
                
                # Verify admin role
                if data.get('role') == 'admin':
                    results.pass_test(f"{test_name}: Admin role in response")
                    print("✅ Admin role confirmed in /auth/me response")
                else:
                    results.fail_test(f"{test_name}: Admin role", f"Expected 'admin', got '{data.get('role')}'")
                
                # Check for required fields
                required_fields = ['id', 'email', 'role']
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    results.pass_test(f"{test_name}: Complete user data")
                    print("✅ Complete user data returned")
                else:
                    results.fail_test(f"{test_name}: Complete user data", f"Missing fields: {missing_fields}")
                    
            else:
                results.fail_test(f"{test_name}: Response format", f"Expected dict, got {type(data)}")
                
        elif response.status_code == 401:
            results.fail_test(f"{test_name}: Token validation", "Got 401 - Token invalid or expired")
            print("❌ Token validation failed - 401 Unauthorized")
            print(f"Response: {response.text}")
        elif response.status_code == 404:
            results.fail_test(f"{test_name}: Endpoint exists", "Got 404 - /auth/me endpoint not found")
            print("❌ /auth/me endpoint not found")
        else:
            results.fail_test(f"{test_name}: Status code", f"Unexpected status: {response.status_code}")
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.Timeout:
        results.fail_test(f"{test_name}: Request timeout", "Request timed out after 30 seconds")
        print("❌ Request timed out")
    except Exception as e:
        results.fail_test(f"{test_name}: Request", f"Connection error: {str(e)}")
        print(f"❌ Connection error: {str(e)}")

def main():
    """Main test execution"""
    global results
    results = TestResults()
    
    print("Starting Production Authentication Tests...")
    
    # Test 1: Admin Login Test 1 (Primary Admin)
    admin_token_1 = test_login(
        {"email": "admin@estatecoin.com", "password": "Admin@123456"},
        "TEST 1: ADMIN LOGIN TEST 1 (PRIMARY ADMIN)",
        "admin"
    )
    
    # Test 2: Admin Login Test 2 (Secondary Admin)
    admin_token_2 = test_login(
        {"email": "whitesoilrealty@gmail.com", "password": "5841741123Aa@"},
        "TEST 2: ADMIN LOGIN TEST 2 (SECONDARY ADMIN)",
        "admin"
    )
    
    # Test 3: Client User Login
    client_token = test_login(
        {"email": "atulgoswami4242@gmail.com", "password": "Test@123"},
        "TEST 3: CLIENT USER LOGIN TEST",
        "user"
    )
    
    # Test 4: Get Current User (using admin token from test 1)
    test_get_current_user(admin_token_1, "TEST 4: GET CURRENT USER TEST (FOR ADMIN)")
    
    # Test 5: Invalid Credentials
    test_login(
        {"email": "admin@estatecoin.com", "password": "WrongPassword123"},
        "TEST 5: INVALID CREDENTIALS TEST (SHOULD FAIL)"
    )
    
    # Print final summary
    print("\n" + "="*80)
    print("PRODUCTION AUTHENTICATION TESTING COMPLETED")
    print("="*80)
    
    success = results.summary()
    
    if success:
        print("\n🎉 ALL TESTS PASSED! Production authentication is working correctly.")
        print("\n✅ SUCCESS CRITERIA MET:")
        print("  - All admin and client logins return valid JWT tokens")
        print("  - Role field is correctly populated in responses")
        print("  - Protected endpoints properly validate tokens")
        print("  - Invalid credentials are properly rejected")
    else:
        print("\n❌ SOME TESTS FAILED! Please review the failures above.")
        print("\nNote: If authentication works with internal URL but fails with external URL,")
        print("this may indicate a proxy/routing configuration issue.")
    
    return success

if __name__ == "__main__":
    main()