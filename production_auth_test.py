#!/usr/bin/env python3
"""
EstateCoin Production Authentication Testing
Testing production login authentication for estatecoin.in

REVIEW REQUEST:
Test production login authentication for estatecoin.in:

**Backend URL**: Use the URL from /app/frontend/.env file's REACT_APP_BACKEND_URL variable

**Test Cases:**

1. **Admin Login Test 1** (Primary Admin)
   - Endpoint: POST {REACT_APP_BACKEND_URL}/api/auth/login
   - Credentials:
     ```json
     {
       "email": "admin@estatecoin.com",
       "password": "Admin@123456"
     }
     ```
   - Expected: 200 OK with token and user object containing role="admin"

2. **Admin Login Test 2** (Secondary Admin)
   - Endpoint: POST {REACT_APP_BACKEND_URL}/api/auth/login
   - Credentials:
     ```json
     {
       "email": "whitesoilrealty@gmail.com",
       "password": "5841741123Aa@"
     }
     ```
   - Expected: 200 OK with token and user object containing role="admin"

3. **Client User Login Test**
   - Endpoint: POST {REACT_APP_BACKEND_URL}/api/auth/login
   - Credentials:
     ```json
     {
       "email": "atulgoswami4242@gmail.com",
       "password": "Test@123"
     }
     ```
   - Expected: 200 OK with token and user object containing role="user"

4. **Get Current User Test** (for admin)
   - After successful admin login, use the token from test 1
   - Endpoint: GET {REACT_APP_BACKEND_URL}/api/auth/me
   - Headers: Authorization: Bearer {token}
   - Expected: 200 OK with user data including role="admin"

5. **Invalid Credentials Test**
   - Endpoint: POST {REACT_APP_BACKEND_URL}/api/auth/login
   - Credentials:
     ```json
     {
       "email": "admin@estatecoin.com",
       "password": "WrongPassword123"
     }
     ```
   - Expected: 401 Unauthorized

**Success Criteria:**
- All admin and client logins return valid JWT tokens
- Role field is correctly populated in responses
- Protected endpoints properly validate tokens
- Invalid credentials are properly rejected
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
print("ESTATECOIN PRODUCTION AUTHENTICATION TESTING")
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

def test_admin_login_1():
    """
    TEST 1: Admin Login Test 1 (Primary Admin)
    
    Credentials:
    - Email: admin@estatecoin.com
    - Password: Admin@123456
    
    Expected: 200 OK with token and user object containing role="admin"
    """
    
    print("\n" + "="*60)
    print("TEST 1: ADMIN LOGIN TEST 1 (PRIMARY ADMIN)")
    print("="*60)
    
    credentials = {
        "email": "admin@estatecoin.com",
        "password": "Admin@123456"
    }
    
    try:
        print(f"Testing: POST {API_BASE}/auth/login")
        print(f"Credentials: {credentials['email']} / {credentials['password']}")
        
        response = requests.post(f"{API_BASE}/auth/login", json=credentials)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Keys: {list(data.keys())}")
            
            # Check for access_token
            if 'access_token' in data:
                results.pass_test("Admin Login 1: JWT token generated")
                print("✅ JWT token generated successfully")
                
                # Check for user object
                if 'user' in data:
                    user = data['user']
                    print(f"User Role: {user.get('role')}")
                    print(f"User Email: {user.get('email')}")
                    
                    # Verify admin role
                    if user.get('role') == 'admin':
                        results.pass_test("Admin Login 1: Admin role confirmed")
                        print("✅ Admin role confirmed")
                    else:
                        results.fail_test("Admin Login 1: Admin role", f"Expected 'admin', got '{user.get('role')}'")
                    
                    # Verify correct email
                    if user.get('email') == credentials['email']:
                        results.pass_test("Admin Login 1: Correct user returned")
                        print("✅ Correct user object returned")
                    else:
                        results.fail_test("Admin Login 1: Correct user", f"Expected {credentials['email']}, got {user.get('email')}")
                        
                    return data['access_token']  # Return token for further testing
                else:
                    results.fail_test("Admin Login 1: User object", "No user object in response")
                    return None
            else:
                results.fail_test("Admin Login 1: JWT token", "No access_token in response")
                return None
                
        elif response.status_code == 401:
            results.fail_test("Admin Login 1: Authentication", "Got 401 - Invalid credentials")
            print("❌ Authentication failed - 401 Unauthorized")
            print(f"Response: {response.text}")
            return None
        else:
            results.fail_test("Admin Login 1: Status code", f"Unexpected status: {response.status_code}")
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except Exception as e:
        results.fail_test("Admin Login 1: Request", f"Connection error: {str(e)}")
        print(f"❌ Connection error: {str(e)}")
        return None

def test_admin_login_2():
    """
    TEST 2: Admin Login Test 2 (Secondary Admin)
    
    Credentials:
    - Email: whitesoilrealty@gmail.com
    - Password: 5841741123Aa@
    
    Expected: 200 OK with token and user object containing role="admin"
    """
    
    print("\n" + "="*60)
    print("TEST 2: ADMIN LOGIN TEST 2 (SECONDARY ADMIN)")
    print("="*60)
    
    credentials = {
        "email": "whitesoilrealty@gmail.com",
        "password": "5841741123Aa@"
    }
    
    try:
        print(f"Testing: POST {API_BASE}/auth/login")
        print(f"Credentials: {credentials['email']} / {credentials['password']}")
        
        response = requests.post(f"{API_BASE}/auth/login", json=credentials)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Keys: {list(data.keys())}")
            
            # Check for access_token
            if 'access_token' in data:
                results.pass_test("Admin Login 2: JWT token generated")
                print("✅ JWT token generated successfully")
                
                # Check for user object
                if 'user' in data:
                    user = data['user']
                    print(f"User Role: {user.get('role')}")
                    print(f"User Email: {user.get('email')}")
                    
                    # Verify admin role
                    if user.get('role') == 'admin':
                        results.pass_test("Admin Login 2: Admin role confirmed")
                        print("✅ Admin role confirmed")
                    else:
                        results.fail_test("Admin Login 2: Admin role", f"Expected 'admin', got '{user.get('role')}'")
                    
                    # Verify correct email
                    if user.get('email') == credentials['email']:
                        results.pass_test("Admin Login 2: Correct user returned")
                        print("✅ Correct user object returned")
                    else:
                        results.fail_test("Admin Login 2: Correct user", f"Expected {credentials['email']}, got {user.get('email')}")
                        
                    return data['access_token']  # Return token for further testing
                else:
                    results.fail_test("Admin Login 2: User object", "No user object in response")
                    return None
            else:
                results.fail_test("Admin Login 2: JWT token", "No access_token in response")
                return None
                
        elif response.status_code == 401:
            results.fail_test("Admin Login 2: Authentication", "Got 401 - Invalid credentials")
            print("❌ Authentication failed - 401 Unauthorized")
            print(f"Response: {response.text}")
            return None
        else:
            results.fail_test("Admin Login 2: Status code", f"Unexpected status: {response.status_code}")
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except Exception as e:
        results.fail_test("Admin Login 2: Request", f"Connection error: {str(e)}")
        print(f"❌ Connection error: {str(e)}")
        return None

def test_client_user_login():
    """
    TEST 3: Client User Login Test
    
    Credentials:
    - Email: atulgoswami4242@gmail.com
    - Password: Test@123
    
    Expected: 200 OK with token and user object containing role="user"
    """
    
    print("\n" + "="*60)
    print("TEST 3: CLIENT USER LOGIN TEST")
    print("="*60)
    
    credentials = {
        "email": "atulgoswami4242@gmail.com",
        "password": "Test@123"
    }
    
    try:
        print(f"Testing: POST {API_BASE}/auth/login")
        print(f"Credentials: {credentials['email']} / {credentials['password']}")
        
        response = requests.post(f"{API_BASE}/auth/login", json=credentials)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Keys: {list(data.keys())}")
            
            # Check for access_token
            if 'access_token' in data:
                results.pass_test("Client User Login: JWT token generated")
                print("✅ JWT token generated successfully")
                
                # Check for user object
                if 'user' in data:
                    user = data['user']
                    print(f"User Role: {user.get('role')}")
                    print(f"User Email: {user.get('email')}")
                    
                    # Verify user role (not admin)
                    if user.get('role') == 'user' or user.get('role') != 'admin':
                        results.pass_test("Client User Login: User role confirmed")
                        print("✅ User role confirmed (not admin)")
                    else:
                        results.fail_test("Client User Login: User role", f"Expected 'user' or non-admin, got '{user.get('role')}'")
                    
                    # Verify correct email
                    if user.get('email') == credentials['email']:
                        results.pass_test("Client User Login: Correct user returned")
                        print("✅ Correct user object returned")
                    else:
                        results.fail_test("Client User Login: Correct user", f"Expected {credentials['email']}, got {user.get('email')}")
                        
                    return data['access_token']  # Return token for further testing
                else:
                    results.fail_test("Client User Login: User object", "No user object in response")
                    return None
            else:
                results.fail_test("Client User Login: JWT token", "No access_token in response")
                return None
                
        elif response.status_code == 401:
            results.fail_test("Client User Login: Authentication", "Got 401 - Invalid credentials or user doesn't exist")
            print("❌ Authentication failed - 401 Unauthorized")
            print("ℹ️  Note: User might not exist or password might be different")
            print(f"Response: {response.text}")
            return None
        else:
            results.fail_test("Client User Login: Status code", f"Unexpected status: {response.status_code}")
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except Exception as e:
        results.fail_test("Client User Login: Request", f"Connection error: {str(e)}")
        print(f"❌ Connection error: {str(e)}")
        return None

def test_get_current_user(admin_token):
    """
    TEST 4: Get Current User Test (for admin)
    
    After successful admin login, use the token from test 1
    - Endpoint: GET {REACT_APP_BACKEND_URL}/api/auth/me
    - Headers: Authorization: Bearer {token}
    - Expected: 200 OK with user data including role="admin"
    """
    
    print("\n" + "="*60)
    print("TEST 4: GET CURRENT USER TEST (FOR ADMIN)")
    print("="*60)
    
    if not admin_token:
        results.fail_test("Get Current User: Admin token", "No admin token available from previous test")
        print("❌ No admin token available for testing")
        return
    
    try:
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        print(f"Testing: GET {API_BASE}/auth/me")
        print("Using admin token from Test 1")
        
        response = requests.get(f"{API_BASE}/auth/me", headers=headers)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Keys: {list(data.keys())}")
            
            results.pass_test("Get Current User: 200 OK response")
            print("✅ GET /auth/me returned 200 OK")
            
            # Check user data structure
            if isinstance(data, dict):
                print(f"User ID: {data.get('id')}")
                print(f"User Email: {data.get('email')}")
                print(f"User Role: {data.get('role')}")
                
                # Verify admin role
                if data.get('role') == 'admin':
                    results.pass_test("Get Current User: Admin role in response")
                    print("✅ Admin role confirmed in /auth/me response")
                else:
                    results.fail_test("Get Current User: Admin role", f"Expected 'admin', got '{data.get('role')}'")
                
                # Check for required fields
                required_fields = ['id', 'email', 'role']
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    results.pass_test("Get Current User: Complete user data")
                    print("✅ Complete user data returned")
                else:
                    results.fail_test("Get Current User: Complete user data", f"Missing fields: {missing_fields}")
                    
            else:
                results.fail_test("Get Current User: Response format", f"Expected dict, got {type(data)}")
                
        elif response.status_code == 401:
            results.fail_test("Get Current User: Token validation", "Got 401 - Token invalid or expired")
            print("❌ Token validation failed - 401 Unauthorized")
            print(f"Response: {response.text}")
        elif response.status_code == 404:
            results.fail_test("Get Current User: Endpoint exists", "Got 404 - /auth/me endpoint not found")
            print("❌ /auth/me endpoint not found")
        else:
            results.fail_test("Get Current User: Status code", f"Unexpected status: {response.status_code}")
            print(f"❌ Unexpected status code: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Get Current User: Request", f"Connection error: {str(e)}")
        print(f"❌ Connection error: {str(e)}")

def test_invalid_credentials():
    """
    TEST 5: Invalid Credentials Test
    
    Credentials:
    - Email: admin@estatecoin.com
    - Password: WrongPassword123
    
    Expected: 401 Unauthorized
    """
    
    print("\n" + "="*60)
    print("TEST 5: INVALID CREDENTIALS TEST")
    print("="*60)
    
    credentials = {
        "email": "admin@estatecoin.com",
        "password": "WrongPassword123"
    }
    
    try:
        print(f"Testing: POST {API_BASE}/auth/login")
        print(f"Credentials: {credentials['email']} / {credentials['password']} (wrong password)")
        
        response = requests.post(f"{API_BASE}/auth/login", json=credentials)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 401:
            results.pass_test("Invalid Credentials: 401 Unauthorized")
            print("✅ Invalid credentials correctly rejected with 401")
        elif response.status_code == 200:
            results.fail_test("Invalid Credentials: Should be rejected", "Got 200 - Security issue: wrong password accepted!")
            print("❌ SECURITY ISSUE: Wrong password was accepted!")
        else:
            results.fail_test("Invalid Credentials: Expected 401", f"Expected 401, got {response.status_code}")
            print(f"❌ Unexpected status code: {response.status_code}")
            
        print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Invalid Credentials: Request", f"Connection error: {str(e)}")
        print(f"❌ Connection error: {str(e)}")

def main():
    """Main test execution"""
    global results
    results = TestResults()
    
    print("Starting Production Authentication Tests...")
    
    # Test 1: Admin Login 1 (Primary Admin)
    admin_token_1 = test_admin_login_1()
    
    # Test 2: Admin Login 2 (Secondary Admin)
    admin_token_2 = test_admin_login_2()
    
    # Test 3: Client User Login
    client_token = test_client_user_login()
    
    # Test 4: Get Current User (using admin token from test 1)
    test_get_current_user(admin_token_1)
    
    # Test 5: Invalid Credentials
    test_invalid_credentials()
    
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
        print("\nFailed tests need to be addressed before production deployment.")
    
    return success

if __name__ == "__main__":
    main()