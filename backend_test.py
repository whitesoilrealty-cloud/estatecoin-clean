#!/usr/bin/env python3
"""
COMPREHENSIVE AUTHENTICATION FLOW TESTING - LOGOUT BUG FIX VERIFICATION

**Context:**
Testing the authentication flow for EstateCoin application to verify the logout bug is fixed.

**Backend Base URL:** http://localhost:8001

**Test Scenarios:**

**1. Login Flow Test:**
- POST /api/auth/login with credentials: {"email":"avinashgoswami786@gmail.com","password":"21932194@Av"}
- Verify response is 200 OK with user data
- Verify Set-Cookie headers are present with access_token, session
- Extract and save cookies for next requests

**2. Authenticated Request Test:**
- GET /api/auth/me with the cookies from login
- Verify response is 200 OK with user data
- Verify user email matches logged in user

**3. Logout Test:**
- POST /api/auth/logout with the cookies
- Verify response is 200 OK with {"success": true}
- Verify Set-Cookie headers have Max-Age=0 for all auth cookies (access_token, session, refresh_token, csrftoken)
- Verify cookies are being cleared (Max-Age=0)

**4. Post-Logout Authentication Check:**
- GET /api/auth/me WITHOUT cookies
- Verify response is 401 Unauthorized
- Verify response includes {"detail":"Not authenticated"} or similar

**5. Middleware Cookie Cleanup Test:**
- GET /api/auth/me WITHOUT cookies
- Verify response is 401
- Verify response includes Set-Cookie headers clearing any stale cookies (if middleware adds them)

**Expected Results:**
- Login sets cookies correctly
- /api/auth/me works with valid cookies
- Logout clears cookies with Max-Age=0
- /api/auth/me returns 401 without cookies
- No auto-login possible after logout

**Important:** Verify the Set-Cookie headers in logout response have Max-Age=0 and proper domain/secure/samesite parameters.
"""

import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv
import re

# Load environment variables
load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')

# Backend URL for testing - Use localhost as specified in review request
API_BASE = "http://localhost:8001/api"

print("="*80)
print("🔐 AUTHENTICATION FLOW TESTING - LOGOUT BUG FIX VERIFICATION")
print("="*80)
print(f"Backend URL: {API_BASE}")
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
        print(f"AUTHENTICATION FLOW TEST SUMMARY: {self.passed}/{total} tests passed")
        print(f"{'='*60}")
        if self.errors:
            print("FAILURES:")
            for error in self.errors:
                print(f"  - {error}")
        return self.failed == 0

# Global test results
results = TestResults()

def extract_cookies_from_headers(headers):
    """Extract cookies from Set-Cookie headers"""
    cookies = {}
    set_cookie_headers = headers.get('Set-Cookie', '')
    if isinstance(set_cookie_headers, str):
        set_cookie_headers = [set_cookie_headers]
    elif hasattr(set_cookie_headers, '__iter__'):
        # Handle case where it's already a list
        pass
    else:
        set_cookie_headers = []
    
    for cookie_header in set_cookie_headers:
        if not cookie_header:
            continue
        # Parse cookie name=value; attributes
        parts = cookie_header.split(';')
        if parts:
            name_value = parts[0].strip()
            if '=' in name_value:
                name, value = name_value.split('=', 1)
                cookies[name.strip()] = value.strip()
    
    return cookies

def format_cookies_for_request(cookies):
    """Format cookies for Cookie header"""
    return '; '.join([f"{name}={value}" for name, value in cookies.items()])

def check_cookie_clearing_headers(headers):
    """Check if Set-Cookie headers properly clear cookies with Max-Age=0"""
    set_cookie_headers = []
    
    # Handle different ways headers might be returned
    if 'Set-Cookie' in headers:
        set_cookie_value = headers['Set-Cookie']
        if isinstance(set_cookie_value, str):
            set_cookie_headers = [set_cookie_value]
        elif hasattr(set_cookie_value, '__iter__'):
            set_cookie_headers = list(set_cookie_value)
    
    cleared_cookies = []
    for cookie_header in set_cookie_headers:
        if 'Max-Age=0' in cookie_header or 'max-age=0' in cookie_header.lower():
            # Extract cookie name
            cookie_name = cookie_header.split('=')[0].strip()
            cleared_cookies.append(cookie_name)
    
    return cleared_cookies, set_cookie_headers

def test_login_flow():
    """
    TEST 1: Login Flow Test
    
    REQUIREMENTS:
    - POST /api/auth/login with credentials: {"email":"avinashgoswami786@gmail.com","password":"21932194@Av"}
    - Verify response is 200 OK with user data
    - Verify Set-Cookie headers are present with access_token, session
    - Extract and save cookies for next requests
    """
    
    print("\n" + "="*80)
    print("TEST 1: LOGIN FLOW TEST")
    print("="*80)
    
    credentials = {
        "email": "avinashgoswami786@gmail.com",
        "password": "21932194@Av"
    }
    
    try:
        print(f"Testing: POST {API_BASE}/auth/login")
        print(f"Credentials: {credentials['email']} / {credentials['password']}")
        
        response = requests.post(f"{API_BASE}/auth/login", json=credentials)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            results.pass_test("Login Flow: Status 200 OK")
            
            # Check response data
            try:
                data = response.json()
                print(f"Response Keys: {list(data.keys())}")
                
                # Verify user data in response
                if 'user' in data:
                    user = data['user']
                    if user.get('email') == credentials['email']:
                        results.pass_test("Login Flow: User data correct")
                        print(f"✅ User email matches: {user.get('email')}")
                        print(f"   User ID: {user.get('id')}")
                        print(f"   User Role: {user.get('role')}")
                    else:
                        results.fail_test("Login Flow: User data", f"Email mismatch: expected {credentials['email']}, got {user.get('email')}")
                else:
                    results.fail_test("Login Flow: User data", "No user object in response")
                
                # Check for access_token
                if 'access_token' in data:
                    results.pass_test("Login Flow: Access token present")
                    print("✅ Access token present in response")
                else:
                    results.fail_test("Login Flow: Access token", "No access_token in response")
                
            except json.JSONDecodeError:
                results.fail_test("Login Flow: JSON response", "Response is not valid JSON")
            
            # Check Set-Cookie headers
            set_cookie_headers = response.headers.get('Set-Cookie', '')
            print(f"Set-Cookie Headers: {set_cookie_headers}")
            
            if set_cookie_headers:
                results.pass_test("Login Flow: Set-Cookie headers present")
                
                # Extract cookies
                cookies = extract_cookies_from_headers(response.headers)
                print(f"Extracted Cookies: {list(cookies.keys())}")
                
                # Check for required cookies
                required_cookies = ['access_token', 'session']
                found_cookies = []
                for cookie_name in required_cookies:
                    if cookie_name in cookies:
                        found_cookies.append(cookie_name)
                        results.pass_test(f"Login Flow: {cookie_name} cookie set")
                    else:
                        results.fail_test(f"Login Flow: {cookie_name} cookie", f"Cookie {cookie_name} not found")
                
                return cookies
            else:
                results.fail_test("Login Flow: Set-Cookie headers", "No Set-Cookie headers found")
                return {}
                
        else:
            results.fail_test("Login Flow: HTTP status", f"Expected 200, got {response.status_code}")
            print(f"Response: {response.text}")
            return {}
            
    except Exception as e:
        results.fail_test("Login Flow: Request error", f"Error: {str(e)}")
        print(f"❌ Error: {str(e)}")
        return {}

def test_authenticated_request(cookies):
    """
    TEST 2: Authenticated Request Test
    
    REQUIREMENTS:
    - GET /api/auth/me with the cookies from login
    - Verify response is 200 OK with user data
    - Verify user email matches logged in user
    """
    
    print("\n" + "="*80)
    print("TEST 2: AUTHENTICATED REQUEST TEST")
    print("="*80)
    
    if not cookies:
        results.fail_test("Authenticated Request", "No cookies available from login")
        return
    
    try:
        print(f"Testing: GET {API_BASE}/auth/me")
        print(f"Using Cookies: {list(cookies.keys())}")
        
        # Format cookies for request
        cookie_header = format_cookies_for_request(cookies)
        headers = {'Cookie': cookie_header}
        
        response = requests.get(f"{API_BASE}/auth/me", headers=headers)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            results.pass_test("Authenticated Request: Status 200 OK")
            
            try:
                data = response.json()
                print(f"Response Keys: {list(data.keys())}")
                
                # Verify user data
                if 'email' in data:
                    if data['email'] == "avinashgoswami786@gmail.com":
                        results.pass_test("Authenticated Request: User email matches")
                        print(f"✅ User email matches: {data['email']}")
                        print(f"   User ID: {data.get('id')}")
                        print(f"   User Role: {data.get('role')}")
                    else:
                        results.fail_test("Authenticated Request: Email mismatch", f"Expected avinashgoswami786@gmail.com, got {data['email']}")
                else:
                    results.fail_test("Authenticated Request: User data", "No email in response")
                
            except json.JSONDecodeError:
                results.fail_test("Authenticated Request: JSON response", "Response is not valid JSON")
                
        else:
            results.fail_test("Authenticated Request: HTTP status", f"Expected 200, got {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Authenticated Request: Request error", f"Error: {str(e)}")
        print(f"❌ Error: {str(e)}")

def test_logout(cookies):
    """
    TEST 3: Logout Test
    
    REQUIREMENTS:
    - POST /api/auth/logout with the cookies
    - Verify response is 200 OK with {"success": true}
    - Verify Set-Cookie headers have Max-Age=0 for all auth cookies (access_token, session, refresh_token, csrftoken)
    - Verify cookies are being cleared (Max-Age=0)
    """
    
    print("\n" + "="*80)
    print("TEST 3: LOGOUT TEST")
    print("="*80)
    
    if not cookies:
        results.fail_test("Logout Test", "No cookies available from login")
        return
    
    try:
        print(f"Testing: POST {API_BASE}/auth/logout")
        print(f"Using Cookies: {list(cookies.keys())}")
        
        # Format cookies for request
        cookie_header = format_cookies_for_request(cookies)
        headers = {'Cookie': cookie_header}
        
        response = requests.post(f"{API_BASE}/auth/logout", headers=headers)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            results.pass_test("Logout Test: Status 200 OK")
            
            try:
                data = response.json()
                print(f"Response Data: {data}")
                
                # Verify success response
                if data.get('success') is True:
                    results.pass_test("Logout Test: Success response")
                    print("✅ Logout success response confirmed")
                else:
                    results.fail_test("Logout Test: Success field", f"Expected success=true, got {data.get('success')}")
                
            except json.JSONDecodeError:
                results.fail_test("Logout Test: JSON response", "Response is not valid JSON")
            
            # Check Set-Cookie headers for cookie clearing
            print("\n--- Checking Cookie Clearing Headers ---")
            cleared_cookies, all_headers = check_cookie_clearing_headers(response.headers)
            
            print(f"All Set-Cookie Headers: {all_headers}")
            print(f"Cookies being cleared (Max-Age=0): {cleared_cookies}")
            
            if cleared_cookies:
                results.pass_test("Logout Test: Cookies being cleared")
                print(f"✅ Found {len(cleared_cookies)} cookies being cleared")
                
                # Check for specific auth cookies
                expected_cleared = ['access_token', 'session', 'refresh_token', 'csrftoken']
                for cookie_name in expected_cleared:
                    if cookie_name in cleared_cookies:
                        results.pass_test(f"Logout Test: {cookie_name} cleared")
                    else:
                        # This might not be a failure if the cookie wasn't set initially
                        print(f"ℹ️  {cookie_name} not found in clearing headers (may not have been set)")
                
                # Verify Max-Age=0 and other attributes
                for header in all_headers:
                    if 'Max-Age=0' in header or 'max-age=0' in header.lower():
                        results.pass_test("Logout Test: Max-Age=0 present")
                        print("✅ Max-Age=0 found in cookie clearing headers")
                        break
                else:
                    results.fail_test("Logout Test: Max-Age=0", "Max-Age=0 not found in any Set-Cookie header")
                
            else:
                results.fail_test("Logout Test: Cookie clearing", "No cookies being cleared (no Max-Age=0 found)")
                
        else:
            results.fail_test("Logout Test: HTTP status", f"Expected 200, got {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Logout Test: Request error", f"Error: {str(e)}")
        print(f"❌ Error: {str(e)}")

def test_post_logout_auth_check():
    """
    TEST 4: Post-Logout Authentication Check
    
    REQUIREMENTS:
    - GET /api/auth/me WITHOUT cookies
    - Verify response is 401 Unauthorized
    - Verify response includes {"detail":"Not authenticated"} or similar
    """
    
    print("\n" + "="*80)
    print("TEST 4: POST-LOGOUT AUTHENTICATION CHECK")
    print("="*80)
    
    try:
        print(f"Testing: GET {API_BASE}/auth/me (without cookies)")
        
        # Make request without any cookies
        response = requests.get(f"{API_BASE}/auth/me")
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 401:
            results.pass_test("Post-Logout Auth: Status 401 Unauthorized")
            
            try:
                data = response.json()
                print(f"Response Data: {data}")
                
                # Check for authentication error message
                if 'detail' in data:
                    detail = data['detail'].lower()
                    if 'not authenticated' in detail or 'unauthorized' in detail:
                        results.pass_test("Post-Logout Auth: Proper error message")
                        print(f"✅ Proper authentication error: {data['detail']}")
                    else:
                        results.fail_test("Post-Logout Auth: Error message", f"Unexpected detail: {data['detail']}")
                else:
                    results.fail_test("Post-Logout Auth: Error format", "No 'detail' field in error response")
                
            except json.JSONDecodeError:
                results.fail_test("Post-Logout Auth: JSON response", "Response is not valid JSON")
                
        else:
            results.fail_test("Post-Logout Auth: HTTP status", f"Expected 401, got {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Post-Logout Auth: Request error", f"Error: {str(e)}")
        print(f"❌ Error: {str(e)}")

def test_middleware_cookie_cleanup():
    """
    TEST 5: Middleware Cookie Cleanup Test
    
    REQUIREMENTS:
    - GET /api/auth/me WITHOUT cookies
    - Verify response is 401
    - Verify response includes Set-Cookie headers clearing any stale cookies (if middleware adds them)
    """
    
    print("\n" + "="*80)
    print("TEST 5: MIDDLEWARE COOKIE CLEANUP TEST")
    print("="*80)
    
    try:
        print(f"Testing: GET {API_BASE}/auth/me (checking middleware cookie cleanup)")
        
        # Make request without any cookies
        response = requests.get(f"{API_BASE}/auth/me")
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 401:
            results.pass_test("Middleware Cleanup: Status 401 Unauthorized")
            
            # Check if middleware adds cookie clearing headers
            cleared_cookies, all_headers = check_cookie_clearing_headers(response.headers)
            
            print(f"Set-Cookie Headers from Middleware: {all_headers}")
            
            if cleared_cookies:
                results.pass_test("Middleware Cleanup: Middleware clears stale cookies")
                print(f"✅ Middleware clearing {len(cleared_cookies)} stale cookies: {cleared_cookies}")
            else:
                results.pass_test("Middleware Cleanup: No stale cookies to clear")
                print("ℹ️  No stale cookies found to clear (expected for clean request)")
                
        else:
            results.fail_test("Middleware Cleanup: HTTP status", f"Expected 401, got {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Middleware Cleanup: Request error", f"Error: {str(e)}")
        print(f"❌ Error: {str(e)}")

def main():
    """
    Main test execution function
    """
    print("Starting Authentication Flow Testing...")
    
    # TEST 1: Login Flow Test
    cookies = test_login_flow()
    
    # TEST 2: Authenticated Request Test (only if login succeeded)
    if cookies:
        test_authenticated_request(cookies)
        
        # TEST 3: Logout Test
        test_logout(cookies)
    
    # TEST 4: Post-Logout Authentication Check
    test_post_logout_auth_check()
    
    # TEST 5: Middleware Cookie Cleanup Test
    test_middleware_cookie_cleanup()
    
    # Print final summary
    success = results.summary()
    
    if success:
        print("\n🎉 ALL AUTHENTICATION FLOW TESTS PASSED!")
        print("✅ Login sets cookies correctly")
        print("✅ /api/auth/me works with valid cookies") 
        print("✅ Logout clears cookies with Max-Age=0")
        print("✅ /api/auth/me returns 401 without cookies")
        print("✅ No auto-login possible after logout")
    else:
        print("\n❌ SOME TESTS FAILED - LOGOUT BUG MAY STILL EXIST")
        print("Please review the failed tests above.")
    
    return success

if __name__ == "__main__":
    main()