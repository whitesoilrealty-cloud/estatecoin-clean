#!/usr/bin/env python3
"""
CRITICAL AUTHENTICATION TESTING FOR PUBLISHED DOMAIN

Test the login authentication on the published domain estatecoin.in to verify it works correctly.

**Test Requirements:**

1. **Admin Login Test on estatecoin.in:**
   - Test URL: https://estatecoin.in/api/auth/login
   - Admin credentials: whitesoilrealty@gmail.com / 5841741123Aa@
   - Verify 200 OK response
   - Verify JWT token is returned
   - Verify user role is 'admin'

2. **Client Login Test on estatecoin.in:**
   - Test URL: https://estatecoin.in/api/auth/login
   - Client credentials: atulgoswami4242@gmail.com / Test@123
   - Verify 200 OK response  
   - Verify JWT token is returned
   - Verify user role is 'user'

3. **CORS Headers Verification:**
   - Include Origin header: "https://estatecoin.in"
   - Verify Access-Control-Allow-Origin in response
   - Verify no CORS errors

4. **Compare with Preview:**
   - Test the same login on preview URL: https://secure-logout-fix.preview.emergentagent.com/api/auth/login
   - Compare results to identify any differences

**Expected Result:** Both estatecoin.in and preview domains should allow successful login with the same credentials.

**Critical:** User reports login works on preview but fails on estatecoin.in. We need to identify WHY this is happening.
"""

import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')

# URLs for testing
PRODUCTION_BACKEND_URL = "https://estatecoin.in"
PREVIEW_BACKEND_URL = "https://secure-logout-fix.preview.emergentagent.com"
PRODUCTION_API_BASE = f"{PRODUCTION_BACKEND_URL}/api"
PREVIEW_API_BASE = f"{PREVIEW_BACKEND_URL}/api"

print("="*80)
print("CRITICAL AUTHENTICATION TESTING FOR PUBLISHED DOMAIN")
print("="*80)
print(f"Production URL: {PRODUCTION_BACKEND_URL}/api")
print(f"Preview URL: {PREVIEW_BACKEND_URL}/api")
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

def test_production_admin_login():
    """
    Test admin login on production domain estatecoin.in
    """
    print("\n" + "="*80)
    print("PRODUCTION ADMIN LOGIN TEST - estatecoin.in")
    print("="*80)
    
    credentials = {
        "email": "whitesoilrealty@gmail.com",
        "password": "5841741123Aa@"
    }
    
    headers = {
        'Content-Type': 'application/json',
        'Origin': 'https://estatecoin.in'
    }
    
    try:
        print(f"Testing: POST {PRODUCTION_API_BASE}/auth/login")
        print(f"Email: {credentials['email']}")
        print(f"Origin: https://estatecoin.in")
        
        response = requests.post(
            f"{PRODUCTION_API_BASE}/auth/login",
            json=credentials,
            headers=headers,
            timeout=30
        )
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        # Check CORS headers
        cors_origin = response.headers.get('Access-Control-Allow-Origin')
        cors_credentials = response.headers.get('Access-Control-Allow-Credentials')
        
        if cors_origin:
            results.pass_test("Production Admin Login: CORS Origin header present")
            print(f"✅ CORS Origin: {cors_origin}")
        else:
            results.fail_test("Production Admin Login: CORS Origin", "No Access-Control-Allow-Origin header")
        
        if cors_credentials:
            results.pass_test("Production Admin Login: CORS Credentials header present")
            print(f"✅ CORS Credentials: {cors_credentials}")
        
        if response.status_code == 200:
            results.pass_test("Production Admin Login: Status 200 OK")
            print("✅ Login successful on production domain")
            
            try:
                data = response.json()
                if 'access_token' in data:
                    results.pass_test("Production Admin Login: JWT token returned")
                    print("✅ JWT token returned")
                    
                    if 'user' in data and data['user'].get('role') == 'admin':
                        results.pass_test("Production Admin Login: Admin role verified")
                        print("✅ Admin role verified")
                        return data['access_token']
                    else:
                        results.fail_test("Production Admin Login: Admin role", "Role not admin or missing")
                else:
                    results.fail_test("Production Admin Login: JWT token", "No access_token in response")
            except json.JSONDecodeError:
                results.fail_test("Production Admin Login: JSON response", "Invalid JSON")
                
        elif response.status_code == 401:
            results.fail_test("Production Admin Login: Authentication", "401 - Invalid credentials")
            print("❌ 401 - Authentication failed on production")
            print(f"Response: {response.text}")
        else:
            results.fail_test("Production Admin Login: Status", f"Unexpected status: {response.status_code}")
            print(f"❌ Unexpected status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Production Admin Login: Request", f"Error: {str(e)}")
        print(f"❌ Request error: {str(e)}")
    
    return None

def test_production_client_login():
    """
    Test client login on production domain estatecoin.in
    """
    print("\n" + "="*80)
    print("PRODUCTION CLIENT LOGIN TEST - estatecoin.in")
    print("="*80)
    
    credentials = {
        "email": "atulgoswami4242@gmail.com",
        "password": "Test@123"
    }
    
    headers = {
        'Content-Type': 'application/json',
        'Origin': 'https://estatecoin.in'
    }
    
    try:
        print(f"Testing: POST {PRODUCTION_API_BASE}/auth/login")
        print(f"Email: {credentials['email']}")
        print(f"Origin: https://estatecoin.in")
        
        response = requests.post(
            f"{PRODUCTION_API_BASE}/auth/login",
            json=credentials,
            headers=headers,
            timeout=30
        )
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        # Check CORS headers
        cors_origin = response.headers.get('Access-Control-Allow-Origin')
        cors_credentials = response.headers.get('Access-Control-Allow-Credentials')
        
        if cors_origin:
            results.pass_test("Production Client Login: CORS Origin header present")
            print(f"✅ CORS Origin: {cors_origin}")
        
        if cors_credentials:
            results.pass_test("Production Client Login: CORS Credentials header present")
            print(f"✅ CORS Credentials: {cors_credentials}")
        
        if response.status_code == 200:
            results.pass_test("Production Client Login: Status 200 OK")
            print("✅ Login successful on production domain")
            
            try:
                data = response.json()
                if 'access_token' in data:
                    results.pass_test("Production Client Login: JWT token returned")
                    print("✅ JWT token returned")
                    
                    if 'user' in data and data['user'].get('role') == 'user':
                        results.pass_test("Production Client Login: User role verified")
                        print("✅ User role verified")
                        return data['access_token']
                    else:
                        results.fail_test("Production Client Login: User role", f"Expected 'user', got '{data.get('user', {}).get('role')}'")
                else:
                    results.fail_test("Production Client Login: JWT token", "No access_token in response")
            except json.JSONDecodeError:
                results.fail_test("Production Client Login: JSON response", "Invalid JSON")
                
        elif response.status_code == 401:
            results.fail_test("Production Client Login: Authentication", "401 - Invalid credentials")
            print("❌ 401 - Authentication failed on production")
            print(f"Response: {response.text}")
        else:
            results.fail_test("Production Client Login: Status", f"Unexpected status: {response.status_code}")
            print(f"❌ Unexpected status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Production Client Login: Request", f"Error: {str(e)}")
        print(f"❌ Request error: {str(e)}")
    
    return None

def test_preview_admin_login():
    """
    Test admin login on preview domain for comparison
    """
    print("\n" + "="*80)
    print("PREVIEW ADMIN LOGIN TEST - fractional-estate-2.preview.emergentagent.com")
    print("="*80)
    
    credentials = {
        "email": "whitesoilrealty@gmail.com",
        "password": "5841741123Aa@"
    }
    
    headers = {
        'Content-Type': 'application/json',
        'Origin': 'https://secure-logout-fix.preview.emergentagent.com'
    }
    
    try:
        print(f"Testing: POST {PREVIEW_API_BASE}/auth/login")
        print(f"Email: {credentials['email']}")
        print(f"Origin: https://secure-logout-fix.preview.emergentagent.com")
        
        response = requests.post(
            f"{PREVIEW_API_BASE}/auth/login",
            json=credentials,
            headers=headers,
            timeout=30
        )
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            results.pass_test("Preview Admin Login: Status 200 OK")
            print("✅ Login successful on preview domain")
            
            try:
                data = response.json()
                if 'access_token' in data:
                    results.pass_test("Preview Admin Login: JWT token returned")
                    print("✅ JWT token returned")
                    
                    if 'user' in data and data['user'].get('role') == 'admin':
                        results.pass_test("Preview Admin Login: Admin role verified")
                        print("✅ Admin role verified")
                        return data['access_token']
                else:
                    results.fail_test("Preview Admin Login: JWT token", "No access_token in response")
            except json.JSONDecodeError:
                results.fail_test("Preview Admin Login: JSON response", "Invalid JSON")
                
        elif response.status_code == 401:
            results.fail_test("Preview Admin Login: Authentication", "401 - Invalid credentials")
            print("❌ 401 - Authentication failed on preview")
        else:
            results.fail_test("Preview Admin Login: Status", f"Unexpected status: {response.status_code}")
            print(f"❌ Unexpected status: {response.status_code}")
            
    except Exception as e:
        results.fail_test("Preview Admin Login: Request", f"Error: {str(e)}")
        print(f"❌ Request error: {str(e)}")
    
    return None

def test_preview_client_login():
    """
    Test client login on preview domain for comparison
    """
    print("\n" + "="*80)
    print("PREVIEW CLIENT LOGIN TEST - fractional-estate-2.preview.emergentagent.com")
    print("="*80)
    
    credentials = {
        "email": "atulgoswami4242@gmail.com",
        "password": "Test@123"
    }
    
    headers = {
        'Content-Type': 'application/json',
        'Origin': 'https://secure-logout-fix.preview.emergentagent.com'
    }
    
    try:
        print(f"Testing: POST {PREVIEW_API_BASE}/auth/login")
        print(f"Email: {credentials['email']}")
        print(f"Origin: https://secure-logout-fix.preview.emergentagent.com")
        
        response = requests.post(
            f"{PREVIEW_API_BASE}/auth/login",
            json=credentials,
            headers=headers,
            timeout=30
        )
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            results.pass_test("Preview Client Login: Status 200 OK")
            print("✅ Login successful on preview domain")
            
            try:
                data = response.json()
                if 'access_token' in data:
                    results.pass_test("Preview Client Login: JWT token returned")
                    print("✅ JWT token returned")
                    
                    if 'user' in data and data['user'].get('role') == 'user':
                        results.pass_test("Preview Client Login: User role verified")
                        print("✅ User role verified")
                        return data['access_token']
                else:
                    results.fail_test("Preview Client Login: JWT token", "No access_token in response")
            except json.JSONDecodeError:
                results.fail_test("Preview Client Login: JSON response", "Invalid JSON")
                
        elif response.status_code == 401:
            results.fail_test("Preview Client Login: Authentication", "401 - Invalid credentials")
            print("❌ 401 - Authentication failed on preview")
        else:
            results.fail_test("Preview Client Login: Status", f"Unexpected status: {response.status_code}")
            print(f"❌ Unexpected status: {response.status_code}")
            
    except Exception as e:
        results.fail_test("Preview Client Login: Request", f"Error: {str(e)}")
        print(f"❌ Request error: {str(e)}")
    
    return None

def test_cors_verification():
    """
    Test CORS headers verification with OPTIONS request
    """
    print("\n" + "="*80)
    print("CORS HEADERS VERIFICATION")
    print("="*80)
    
    # Test CORS preflight for production
    try:
        print(f"Testing CORS preflight: OPTIONS {PRODUCTION_API_BASE}/auth/login")
        
        headers = {
            'Origin': 'https://estatecoin.in',
            'Access-Control-Request-Method': 'POST',
            'Access-Control-Request-Headers': 'Content-Type'
        }
        
        response = requests.options(
            f"{PRODUCTION_API_BASE}/auth/login",
            headers=headers,
            timeout=30
        )
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        # Check CORS headers
        allow_origin = response.headers.get('Access-Control-Allow-Origin')
        allow_methods = response.headers.get('Access-Control-Allow-Methods')
        allow_headers = response.headers.get('Access-Control-Allow-Headers')
        allow_credentials = response.headers.get('Access-Control-Allow-Credentials')
        
        if allow_origin:
            results.pass_test("CORS Verification: Access-Control-Allow-Origin present")
            print(f"✅ Access-Control-Allow-Origin: {allow_origin}")
            
            if allow_origin == 'https://estatecoin.in':
                results.pass_test("CORS Verification: Origin matches request")
                print("✅ Origin matches request origin")
            else:
                print(f"⚠️  Origin mismatch: expected 'https://estatecoin.in', got '{allow_origin}'")
        else:
            results.fail_test("CORS Verification: Access-Control-Allow-Origin", "Header missing")
        
        if allow_credentials:
            results.pass_test("CORS Verification: Access-Control-Allow-Credentials present")
            print(f"✅ Access-Control-Allow-Credentials: {allow_credentials}")
        
        if allow_methods:
            results.pass_test("CORS Verification: Access-Control-Allow-Methods present")
            print(f"✅ Access-Control-Allow-Methods: {allow_methods}")
        
        if allow_headers:
            results.pass_test("CORS Verification: Access-Control-Allow-Headers present")
            print(f"✅ Access-Control-Allow-Headers: {allow_headers}")
            
    except Exception as e:
        results.fail_test("CORS Verification: OPTIONS request", f"Error: {str(e)}")
        print(f"❌ CORS preflight error: {str(e)}")

if __name__ == "__main__":
    results = TestResults()
    
    print("Starting critical authentication testing for published domain...")
    
    # Test 1: Production Admin Login
    production_admin_token = test_production_admin_login()
    
    # Test 2: Production Client Login  
    production_client_token = test_production_client_login()
    
    # Test 3: CORS Headers Verification
    test_cors_verification()
    
    # Test 4: Preview Domain Comparison
    preview_admin_token = test_preview_admin_login()
    preview_client_token = test_preview_client_login()
    
    # Compare Results
    print("\n" + "="*80)
    print("DOMAIN COMPARISON RESULTS")
    print("="*80)
    
    print(f"Production Admin Login: {'✅ SUCCESS' if production_admin_token else '❌ FAILED'}")
    print(f"Production Client Login: {'✅ SUCCESS' if production_client_token else '❌ FAILED'}")
    print(f"Preview Admin Login: {'✅ SUCCESS' if preview_admin_token else '❌ FAILED'}")
    print(f"Preview Client Login: {'✅ SUCCESS' if preview_client_token else '❌ FAILED'}")
    
    # Analysis
    print("\n" + "="*80)
    print("ANALYSIS")
    print("="*80)
    
    if production_admin_token and production_client_token:
        print("✅ RESULT: Both admin and client login work on production domain")
        print("✅ No authentication issues found on estatecoin.in")
    elif preview_admin_token and preview_client_token and not (production_admin_token and production_client_token):
        print("❌ ISSUE CONFIRMED: Login works on preview but fails on production")
        print("🔍 INVESTIGATION NEEDED:")
        print("   - Check if production and preview point to same backend")
        print("   - Verify CORS configuration for estatecoin.in")
        print("   - Check if there are different database instances")
        print("   - Verify SSL/TLS configuration on production")
    else:
        print("⚠️  MIXED RESULTS: Some logins work, others don't")
        print("🔍 DETAILED INVESTIGATION NEEDED")
    
    # Final Summary
    success = results.summary()
    
    if success:
        print("\n🎉 ALL TESTS PASSED! Authentication working on both domains.")
    else:
        print(f"\n❌ {results.failed} TESTS FAILED.")
        print("\n🔧 CRITICAL ISSUES FOUND:")
        for error in results.errors:
            print(f"   - {error}")
    
    print(f"\n📊 FINAL RESULT: {results.passed}/{results.passed + results.failed} tests passed")
    
    exit(0 if success else 1)