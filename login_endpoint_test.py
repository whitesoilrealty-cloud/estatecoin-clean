#!/usr/bin/env python3
"""
LOGIN ENDPOINT TESTING - Confirm Authentication Issue

Based on the database investigation, we found:
- Admin user (whitesoilrealty@gmail.com) has valid bcrypt password hash
- Client user (avinashgoswami786@gmail.com) has NO password hash (NULL/empty)

This script will test the actual login endpoints to confirm this finding.
"""

import requests
import json
import os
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
print("🔐 LOGIN ENDPOINT TESTING")
print("="*80)
print(f"Backend URL: {API_BASE}")
print("="*80)

def test_login(email, password, expected_result):
    """Test login endpoint with specific credentials"""
    
    print(f"\n🧪 TESTING LOGIN: {email}")
    print("-" * 50)
    
    try:
        headers = {
            'Content-Type': 'application/json',
            'Origin': 'https://estatecoin.in'
        }
        
        response = requests.post(
            f"{API_BASE}/auth/login", 
            json={"email": email, "password": password},
            headers=headers,
            timeout=10
        )
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ LOGIN SUCCESSFUL")
            try:
                data = response.json()
                if 'access_token' in data:
                    print("✅ JWT token returned")
                    if 'user' in data:
                        user = data['user']
                        print(f"✅ User role: {user.get('role')}")
                        print(f"✅ User email: {user.get('email')}")
                    return True
                else:
                    print("❌ No access_token in response")
                    return False
            except json.JSONDecodeError:
                print("❌ Invalid JSON response")
                return False
                
        elif response.status_code == 401:
            print("❌ LOGIN FAILED - 401 Unauthorized")
            try:
                error_data = response.json()
                print(f"Error details: {error_data}")
            except:
                print(f"Error response: {response.text}")
            return False
                
        else:
            print(f"❌ Unexpected status: {response.status_code}")
            print(f"Response: {response.text}")
            return False
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Request error: {str(e)}")
        return False

def main():
    """Main testing function"""
    
    print("\nTesting both users to confirm database findings...")
    
    # Test admin user (should work - has password hash)
    admin_success = test_login(
        "whitesoilrealty@gmail.com", 
        "5841741123Aa@", 
        "SUCCESS"
    )
    
    # Test client user (should fail - no password hash)
    client_success = test_login(
        "avinashgoswami786@gmail.com", 
        "21932194@Av", 
        "FAIL"
    )
    
    print("\n" + "="*60)
    print("ENDPOINT TEST SUMMARY")
    print("="*60)
    
    print(f"Admin login (whitesoilrealty@gmail.com): {'✅ SUCCESS' if admin_success else '❌ FAILED'}")
    print(f"Client login (avinashgoswami786@gmail.com): {'✅ SUCCESS' if client_success else '❌ FAILED'}")
    
    if admin_success and not client_success:
        print("\n🎯 ENDPOINT TEST CONFIRMS DATABASE FINDINGS:")
        print("   ✅ Admin login works (has valid password hash)")
        print("   ❌ Client login fails (no password hash in database)")
        print("\n💡 SOLUTION CONFIRMED:")
        print("   Client user needs password reset or manual password setting")
    
    elif not admin_success and not client_success:
        print("\n⚠️  BOTH LOGINS FAILED:")
        print("   This might indicate a broader authentication system issue")
        print("   Or network connectivity problems")
    
    elif admin_success and client_success:
        print("\n🤔 UNEXPECTED: BOTH LOGINS SUCCEEDED")
        print("   This contradicts the database findings")
        print("   Need further investigation")
    
    else:
        print("\n🤔 UNEXPECTED RESULT PATTERN")
        print("   Need further investigation")

if __name__ == "__main__":
    main()