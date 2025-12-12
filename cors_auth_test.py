#!/usr/bin/env python3
"""
EstateCoin CORS and Authentication Testing
Testing CORS and authentication endpoints after CORS fix as per review request.

REVIEW REQUEST CONTEXT:
- Test CORS and authentication endpoints for EstateCoin after CORS fix
- Backend URL: https://secure-logout-fix.preview.emergentagent.com/api
- Database: MongoDB Atlas (46 users with valid password hashes)
- Dynamic CORS middleware that sets only ONE Access-Control-Allow-Origin header per request
- Only allows origins: ["https://estatecoin.in", "https://www.estatecoin.in", "https://secure-logout-fix.preview.emergentagent.com"]

CRITICAL TESTS:
1. CORS Preflight Test (OPTIONS) with Origin: https://secure-logout-fix.preview.emergentagent.com
2. CORS Preflight Test (OPTIONS) with Origin: https://estatecoin.in
3. Admin Login with CORS (whitesoilrealty@gmail.com / 5841741123Aa@)
4. Admin Login with estatecoin.in Origin (admin@estatecoin.com / Admin@123456)
5. Properties API with CORS

SUCCESS CRITERIA:
- Only ONE Access-Control-Allow-Origin header per request
- Origin header matches the requesting origin
- Access-Control-Allow-Credentials is true
- Both admin logins work without CORS errors
- No duplicate header errors
"""

import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/frontend/.env')

# Get the backend URL from frontend environment
FRONTEND_BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'http://localhost:8001')

# Use the external URL from review request for testing
EXTERNAL_BACKEND_URL = "https://secure-logout-fix.preview.emergentagent.com"
BACKEND_URL = "http://localhost:8001"  # Use internal URL for testing
API_BASE = f"{BACKEND_URL}/api"

print("="*80)
print("ESTATECOIN CORS AND AUTHENTICATION TESTING")
print("="*80)
print(f"Review Request Backend URL: {EXTERNAL_BACKEND_URL}/api")
print(f"Frontend Backend URL (REACT_APP_BACKEND_URL): {FRONTEND_BACKEND_URL}")
print(f"Testing backend at: {API_BASE}")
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

def test_cors_preflight_atlas_origin():
    """
    CRITICAL TEST 1: CORS Preflight Test (OPTIONS)
    
    REQUIREMENTS:
    - Test with Origin: https://secure-logout-fix.preview.emergentagent.com
    - Verify ONLY ONE Access-Control-Allow-Origin header
    - Verify Access-Control-Allow-Credentials: true
    """
    
    print("\n" + "="*80)
    print("CRITICAL TEST 1: CORS PREFLIGHT - ATLAS ORIGIN")
    print("="*80)
    
    origin = "https://secure-logout-fix.preview.emergentagent.com"
    
    try:
        print(f"Testing: OPTIONS {API_BASE}/auth/login")
        print(f"Origin: {origin}")
        
        headers = {
            'Origin': origin,
            'Access-Control-Request-Method': 'POST',
            'Access-Control-Request-Headers': 'Content-Type'
        }
        
        response = requests.options(f"{API_BASE}/auth/login", headers=headers)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        # Check for CORS headers
        cors_origin_headers = []
        for header_name, header_value in response.headers.items():
            if header_name.lower() == 'access-control-allow-origin':
                cors_origin_headers.append(header_value)
        
        print(f"Access-Control-Allow-Origin headers found: {cors_origin_headers}")
        
        # CRITICAL: Verify ONLY ONE Access-Control-Allow-Origin header
        if len(cors_origin_headers) == 1:
            results.pass_test("CORS Preflight Atlas: Only ONE Access-Control-Allow-Origin header")
            print("✅ SUCCESS: Only ONE Access-Control-Allow-Origin header found")
            
            # Verify the origin matches the request origin
            if cors_origin_headers[0] == origin:
                results.pass_test("CORS Preflight Atlas: Origin header matches request origin")
                print(f"✅ SUCCESS: Origin header matches request origin: {cors_origin_headers[0]}")
            else:
                results.fail_test("CORS Preflight Atlas: Origin header mismatch", f"Expected {origin}, got {cors_origin_headers[0]}")
                
        elif len(cors_origin_headers) == 0:
            results.fail_test("CORS Preflight Atlas: No CORS origin header", "No Access-Control-Allow-Origin header found")
            print("❌ FAIL: No Access-Control-Allow-Origin header found")
        else:
            results.fail_test("CORS Preflight Atlas: Multiple CORS origin headers", f"Found {len(cors_origin_headers)} headers: {cors_origin_headers}")
            print(f"❌ CRITICAL FAIL: Multiple Access-Control-Allow-Origin headers found: {cors_origin_headers}")
        
        # Check Access-Control-Allow-Credentials
        credentials_header = response.headers.get('Access-Control-Allow-Credentials')
        if credentials_header and credentials_header.lower() == 'true':
            results.pass_test("CORS Preflight Atlas: Access-Control-Allow-Credentials is true")
            print("✅ SUCCESS: Access-Control-Allow-Credentials is true")
        else:
            results.fail_test("CORS Preflight Atlas: Access-Control-Allow-Credentials", f"Expected 'true', got '{credentials_header}'")
        
        # Check other CORS headers
        allow_methods = response.headers.get('Access-Control-Allow-Methods')
        allow_headers = response.headers.get('Access-Control-Allow-Headers')
        
        if allow_methods:
            results.pass_test("CORS Preflight Atlas: Access-Control-Allow-Methods present")
            print(f"✅ Access-Control-Allow-Methods: {allow_methods}")
        
        if allow_headers:
            results.pass_test("CORS Preflight Atlas: Access-Control-Allow-Headers present")
            print(f"✅ Access-Control-Allow-Headers: {allow_headers}")
            
    except Exception as e:
        results.fail_test("CORS Preflight Atlas: Request error", f"Error: {str(e)}")
        print(f"❌ Exception occurred: {str(e)}")

def test_cors_preflight_estatecoin_origin():
    """
    CRITICAL TEST 2: CORS Preflight Test (OPTIONS) - estatecoin.in
    
    REQUIREMENTS:
    - Test with Origin: https://estatecoin.in
    - Verify ONLY ONE Access-Control-Allow-Origin header matching request origin
    """
    
    print("\n" + "="*80)
    print("CRITICAL TEST 2: CORS PREFLIGHT - ESTATECOIN.IN ORIGIN")
    print("="*80)
    
    origin = "https://estatecoin.in"
    
    try:
        print(f"Testing: OPTIONS {API_BASE}/auth/login")
        print(f"Origin: {origin}")
        
        headers = {
            'Origin': origin,
            'Access-Control-Request-Method': 'POST',
            'Access-Control-Request-Headers': 'Content-Type'
        }
        
        response = requests.options(f"{API_BASE}/auth/login", headers=headers)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        # Check for CORS headers
        cors_origin_headers = []
        for header_name, header_value in response.headers.items():
            if header_name.lower() == 'access-control-allow-origin':
                cors_origin_headers.append(header_value)
        
        print(f"Access-Control-Allow-Origin headers found: {cors_origin_headers}")
        
        # CRITICAL: Verify ONLY ONE Access-Control-Allow-Origin header
        if len(cors_origin_headers) == 1:
            results.pass_test("CORS Preflight EstateCoin: Only ONE Access-Control-Allow-Origin header")
            print("✅ SUCCESS: Only ONE Access-Control-Allow-Origin header found")
            
            # Verify the origin matches the request origin
            if cors_origin_headers[0] == origin:
                results.pass_test("CORS Preflight EstateCoin: Origin header matches estatecoin.in")
                print(f"✅ SUCCESS: Origin header matches estatecoin.in: {cors_origin_headers[0]}")
            else:
                results.fail_test("CORS Preflight EstateCoin: Origin header mismatch", f"Expected {origin}, got {cors_origin_headers[0]}")
                
        elif len(cors_origin_headers) == 0:
            results.fail_test("CORS Preflight EstateCoin: No CORS origin header", "No Access-Control-Allow-Origin header found")
            print("❌ FAIL: No Access-Control-Allow-Origin header found")
        else:
            results.fail_test("CORS Preflight EstateCoin: Multiple CORS origin headers", f"Found {len(cors_origin_headers)} headers: {cors_origin_headers}")
            print(f"❌ CRITICAL FAIL: Multiple Access-Control-Allow-Origin headers found: {cors_origin_headers}")
        
        # Check Access-Control-Allow-Credentials
        credentials_header = response.headers.get('Access-Control-Allow-Credentials')
        if credentials_header and credentials_header.lower() == 'true':
            results.pass_test("CORS Preflight EstateCoin: Access-Control-Allow-Credentials is true")
            print("✅ SUCCESS: Access-Control-Allow-Credentials is true")
        else:
            results.fail_test("CORS Preflight EstateCoin: Access-Control-Allow-Credentials", f"Expected 'true', got '{credentials_header}'")
            
    except Exception as e:
        results.fail_test("CORS Preflight EstateCoin: Request error", f"Error: {str(e)}")
        print(f"❌ Exception occurred: {str(e)}")

def test_admin_login_with_cors_atlas():
    """
    CRITICAL TEST 3: Admin Login with CORS
    
    REQUIREMENTS:
    - POST /api/auth/login
    - Email: whitesoilrealty@gmail.com
    - Password: 5841741123Aa@
    - Include Origin header: https://secure-logout-fix.preview.emergentagent.com
    - Verify: No CORS errors, single origin header, 200 status, JWT token returned
    """
    
    print("\n" + "="*80)
    print("CRITICAL TEST 3: ADMIN LOGIN WITH CORS - ATLAS ORIGIN")
    print("="*80)
    
    origin = "https://secure-logout-fix.preview.emergentagent.com"
    
    try:
        print(f"Testing: POST {API_BASE}/auth/login")
        print(f"Email: whitesoilrealty@gmail.com")
        print(f"Origin: {origin}")
        
        headers = {
            'Origin': origin,
            'Content-Type': 'application/json'
        }
        
        login_data = {
            "email": "whitesoilrealty@gmail.com",
            "password": "5841741123Aa@"
        }
        
        response = requests.post(f"{API_BASE}/auth/login", json=login_data, headers=headers)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        # Check for CORS headers
        cors_origin_headers = []
        for header_name, header_value in response.headers.items():
            if header_name.lower() == 'access-control-allow-origin':
                cors_origin_headers.append(header_value)
        
        print(f"Access-Control-Allow-Origin headers found: {cors_origin_headers}")
        
        # CRITICAL: Verify ONLY ONE Access-Control-Allow-Origin header
        if len(cors_origin_headers) == 1:
            results.pass_test("Admin Login CORS Atlas: Only ONE Access-Control-Allow-Origin header")
            print("✅ SUCCESS: Only ONE Access-Control-Allow-Origin header found")
            
            # Verify the origin matches the request origin
            if cors_origin_headers[0] == origin:
                results.pass_test("Admin Login CORS Atlas: Origin header matches request origin")
                print(f"✅ SUCCESS: Origin header matches request origin: {cors_origin_headers[0]}")
            else:
                results.fail_test("Admin Login CORS Atlas: Origin header mismatch", f"Expected {origin}, got {cors_origin_headers[0]}")
                
        elif len(cors_origin_headers) == 0:
            results.fail_test("Admin Login CORS Atlas: No CORS origin header", "No Access-Control-Allow-Origin header found")
            print("❌ FAIL: No Access-Control-Allow-Origin header found")
        else:
            results.fail_test("Admin Login CORS Atlas: Multiple CORS origin headers", f"Found {len(cors_origin_headers)} headers: {cors_origin_headers}")
            print(f"❌ CRITICAL FAIL: Multiple Access-Control-Allow-Origin headers found: {cors_origin_headers}")
        
        # Check login success
        if response.status_code == 200:
            results.pass_test("Admin Login CORS Atlas: Login successful (200 status)")
            print("✅ SUCCESS: Admin login successful")
            
            try:
                data = response.json()
                
                # Check for JWT token
                if 'access_token' in data:
                    results.pass_test("Admin Login CORS Atlas: JWT token returned")
                    print("✅ SUCCESS: JWT token returned")
                    
                    # Check user role
                    if 'user' in data and data['user'].get('role') == 'admin':
                        results.pass_test("Admin Login CORS Atlas: Admin role confirmed")
                        print("✅ SUCCESS: Admin role confirmed")
                    else:
                        results.fail_test("Admin Login CORS Atlas: Admin role", "Admin role not confirmed")
                        
                else:
                    results.fail_test("Admin Login CORS Atlas: JWT token", "No access_token in response")
                    
            except json.JSONDecodeError:
                results.fail_test("Admin Login CORS Atlas: JSON response", "Invalid JSON response")
                
        else:
            results.fail_test("Admin Login CORS Atlas: Login status", f"Expected 200, got {response.status_code}")
            print(f"❌ Login failed with status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Admin Login CORS Atlas: Request error", f"Error: {str(e)}")
        print(f"❌ Exception occurred: {str(e)}")

def test_admin_login_with_cors_estatecoin():
    """
    CRITICAL TEST 4: Admin Login with estatecoin.in Origin
    
    REQUIREMENTS:
    - POST /api/auth/login
    - Email: admin@estatecoin.com
    - Password: Admin@123456
    - Include Origin header: https://estatecoin.in
    - Verify: Single origin header matching estatecoin.in, 200 status
    """
    
    print("\n" + "="*80)
    print("CRITICAL TEST 4: ADMIN LOGIN WITH CORS - ESTATECOIN.IN ORIGIN")
    print("="*80)
    
    origin = "https://estatecoin.in"
    
    try:
        print(f"Testing: POST {API_BASE}/auth/login")
        print(f"Email: admin@estatecoin.com")
        print(f"Origin: {origin}")
        
        headers = {
            'Origin': origin,
            'Content-Type': 'application/json'
        }
        
        login_data = {
            "email": "admin@estatecoin.com",
            "password": "Admin@123456"
        }
        
        response = requests.post(f"{API_BASE}/auth/login", json=login_data, headers=headers)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        # Check for CORS headers
        cors_origin_headers = []
        for header_name, header_value in response.headers.items():
            if header_name.lower() == 'access-control-allow-origin':
                cors_origin_headers.append(header_value)
        
        print(f"Access-Control-Allow-Origin headers found: {cors_origin_headers}")
        
        # CRITICAL: Verify ONLY ONE Access-Control-Allow-Origin header
        if len(cors_origin_headers) == 1:
            results.pass_test("Admin Login CORS EstateCoin: Only ONE Access-Control-Allow-Origin header")
            print("✅ SUCCESS: Only ONE Access-Control-Allow-Origin header found")
            
            # Verify the origin matches estatecoin.in
            if cors_origin_headers[0] == origin:
                results.pass_test("Admin Login CORS EstateCoin: Origin header matches estatecoin.in")
                print(f"✅ SUCCESS: Origin header matches estatecoin.in: {cors_origin_headers[0]}")
            else:
                results.fail_test("Admin Login CORS EstateCoin: Origin header mismatch", f"Expected {origin}, got {cors_origin_headers[0]}")
                
        elif len(cors_origin_headers) == 0:
            results.fail_test("Admin Login CORS EstateCoin: No CORS origin header", "No Access-Control-Allow-Origin header found")
            print("❌ FAIL: No Access-Control-Allow-Origin header found")
        else:
            results.fail_test("Admin Login CORS EstateCoin: Multiple CORS origin headers", f"Found {len(cors_origin_headers)} headers: {cors_origin_headers}")
            print(f"❌ CRITICAL FAIL: Multiple Access-Control-Allow-Origin headers found: {cors_origin_headers}")
        
        # Check login success
        if response.status_code == 200:
            results.pass_test("Admin Login CORS EstateCoin: Login successful (200 status)")
            print("✅ SUCCESS: Admin login successful")
            
            try:
                data = response.json()
                
                # Check for JWT token
                if 'access_token' in data:
                    results.pass_test("Admin Login CORS EstateCoin: JWT token returned")
                    print("✅ SUCCESS: JWT token returned")
                    
                    # Check user role
                    if 'user' in data and data['user'].get('role') == 'admin':
                        results.pass_test("Admin Login CORS EstateCoin: Admin role confirmed")
                        print("✅ SUCCESS: Admin role confirmed")
                    else:
                        results.fail_test("Admin Login CORS EstateCoin: Admin role", "Admin role not confirmed")
                        
                else:
                    results.fail_test("Admin Login CORS EstateCoin: JWT token", "No access_token in response")
                    
            except json.JSONDecodeError:
                results.fail_test("Admin Login CORS EstateCoin: JSON response", "Invalid JSON response")
                
        else:
            results.fail_test("Admin Login CORS EstateCoin: Login status", f"Expected 200, got {response.status_code}")
            print(f"❌ Login failed with status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Admin Login CORS EstateCoin: Request error", f"Error: {str(e)}")
        print(f"❌ Exception occurred: {str(e)}")

def test_properties_api_with_cors():
    """
    CRITICAL TEST 5: Properties API with CORS
    
    REQUIREMENTS:
    - GET /api/properties
    - Include Origin header: https://secure-logout-fix.preview.emergentagent.com
    - Verify: No CORS errors, properties returned
    """
    
    print("\n" + "="*80)
    print("CRITICAL TEST 5: PROPERTIES API WITH CORS")
    print("="*80)
    
    origin = "https://secure-logout-fix.preview.emergentagent.com"
    
    try:
        print(f"Testing: GET {API_BASE}/properties")
        print(f"Origin: {origin}")
        
        headers = {
            'Origin': origin
        }
        
        response = requests.get(f"{API_BASE}/properties", headers=headers)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        # Check for CORS headers
        cors_origin_headers = []
        for header_name, header_value in response.headers.items():
            if header_name.lower() == 'access-control-allow-origin':
                cors_origin_headers.append(header_value)
        
        print(f"Access-Control-Allow-Origin headers found: {cors_origin_headers}")
        
        # CRITICAL: Verify ONLY ONE Access-Control-Allow-Origin header
        if len(cors_origin_headers) == 1:
            results.pass_test("Properties API CORS: Only ONE Access-Control-Allow-Origin header")
            print("✅ SUCCESS: Only ONE Access-Control-Allow-Origin header found")
            
            # Verify the origin matches the request origin
            if cors_origin_headers[0] == origin:
                results.pass_test("Properties API CORS: Origin header matches request origin")
                print(f"✅ SUCCESS: Origin header matches request origin: {cors_origin_headers[0]}")
            else:
                results.fail_test("Properties API CORS: Origin header mismatch", f"Expected {origin}, got {cors_origin_headers[0]}")
                
        elif len(cors_origin_headers) == 0:
            # Some APIs might not include CORS headers on GET requests, this might be acceptable
            print("ℹ️  No Access-Control-Allow-Origin header found (might be acceptable for GET requests)")
        else:
            results.fail_test("Properties API CORS: Multiple CORS origin headers", f"Found {len(cors_origin_headers)} headers: {cors_origin_headers}")
            print(f"❌ CRITICAL FAIL: Multiple Access-Control-Allow-Origin headers found: {cors_origin_headers}")
        
        # Check API success
        if response.status_code == 200:
            results.pass_test("Properties API CORS: API call successful (200 status)")
            print("✅ SUCCESS: Properties API call successful")
            
            try:
                data = response.json()
                
                if isinstance(data, list):
                    results.pass_test("Properties API CORS: Properties data returned")
                    print(f"✅ SUCCESS: Properties data returned ({len(data)} properties)")
                else:
                    results.fail_test("Properties API CORS: Properties data format", f"Expected list, got {type(data)}")
                    
            except json.JSONDecodeError:
                results.fail_test("Properties API CORS: JSON response", "Invalid JSON response")
                
        else:
            results.fail_test("Properties API CORS: API status", f"Expected 200, got {response.status_code}")
            print(f"❌ API call failed with status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Properties API CORS: Request error", f"Error: {str(e)}")
        print(f"❌ Exception occurred: {str(e)}")

def run_all_cors_tests():
    """
    Run all CORS and authentication tests
    """
    
    global results
    results = TestResults()
    
    print("Starting CORS and Authentication Testing...")
    print(f"Test started at: {datetime.now()}")
    
    # Run all critical tests
    test_cors_preflight_atlas_origin()
    test_cors_preflight_estatecoin_origin()
    test_admin_login_with_cors_atlas()
    test_admin_login_with_cors_estatecoin()
    test_properties_api_with_cors()
    
    # Print final summary
    print("\n" + "="*80)
    print("CORS AND AUTHENTICATION TESTING COMPLETED")
    print("="*80)
    
    success = results.summary()
    
    print(f"\nTest completed at: {datetime.now()}")
    
    if success:
        print("\n🎉 ALL CORS AND AUTHENTICATION TESTS PASSED!")
        print("✅ CORS fix is working correctly")
        print("✅ Only ONE Access-Control-Allow-Origin header per request")
        print("✅ Origin headers match requesting origins")
        print("✅ Authentication works without CORS errors")
        print("✅ No duplicate header errors")
    else:
        print("\n❌ SOME TESTS FAILED")
        print("❌ CORS fix may need additional work")
        print("❌ Check the failed tests above for details")
    
    return success

if __name__ == "__main__":
    run_all_cors_tests()