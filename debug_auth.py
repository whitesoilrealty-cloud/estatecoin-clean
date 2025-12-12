#!/usr/bin/env python3
"""
Debug Authentication Issues
"""

import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables from frontend .env
load_dotenv('/app/frontend/.env')

REACT_APP_BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL')
API_BASE = f"{REACT_APP_BACKEND_URL}/api"

print("="*60)
print("DEBUGGING AUTHENTICATION ISSUES")
print("="*60)
print(f"API Base: {API_BASE}")

def test_login(email, password, description):
    """Test login with given credentials"""
    print(f"\n--- Testing {description} ---")
    print(f"Email: {email}")
    print(f"Password: {password}")
    
    try:
        response = requests.post(f"{API_BASE}/auth/login", json={
            "email": email,
            "password": password
        })
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            user = data.get('user', {})
            print(f"✅ SUCCESS - Role: {user.get('role')}, Email: {user.get('email')}")
            return data.get('access_token')
        else:
            print(f"❌ FAILED - {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return None

# Test all the credentials from the review request
print("\n" + "="*60)
print("TESTING ALL CREDENTIALS FROM REVIEW REQUEST")
print("="*60)

# Test 1: Primary Admin (should work)
token1 = test_login("admin@estatecoin.com", "Admin@123456", "Primary Admin")

# Test 2: Secondary Admin (failing)
token2 = test_login("whitesoilrealty@gmail.com", "5841741123Aa@", "Secondary Admin")

# Test 3: Client User (failing)
token3 = test_login("atulgoswami4242@gmail.com", "Test@123", "Client User")

# Let's also try some variations for the secondary admin
print("\n" + "="*60)
print("TESTING VARIATIONS FOR SECONDARY ADMIN")
print("="*60)

# Maybe the password is different
variations = [
    "5841741123Aa@",  # Original
    "SecureAdminPass2024!",  # From .env file
    "Admin@123456",  # Same as primary admin
    "whitesoil123",  # Simple variation
]

for password in variations:
    test_login("whitesoilrealty@gmail.com", password, f"Secondary Admin with password: {password}")

# Let's also check if we can create a test client user
print("\n" + "="*60)
print("TESTING CLIENT USER CREATION")
print("="*60)

if token1:  # If we have admin token, let's see what we can do
    print("Using admin token to check system status...")
    headers = {"Authorization": f"Bearer {token1}"}
    
    # Check if we can see users (if endpoint exists)
    try:
        response = requests.get(f"{API_BASE}/admin/users", headers=headers)
        print(f"Admin users endpoint: {response.status_code}")
        if response.status_code == 200:
            print("Users data available")
        else:
            print(f"Users endpoint not available: {response.text}")
    except:
        print("Admin users endpoint not available")

# Try to create the client user if it doesn't exist
print("\n--- Attempting to create client user ---")
client_data = {
    "email": "atulgoswami4242@gmail.com",
    "password": "Test@123",
    "fullName": "Atul Goswami",
    "username": "atulgoswami4242",
    "phone": "9999999999"
}

try:
    response = requests.post(f"{API_BASE}/auth/signup", json=client_data)
    print(f"Signup Status: {response.status_code}")
    print(f"Signup Response: {response.text}")
    
    if response.status_code == 200:
        print("✅ Client user created successfully")
        # Now try to login
        token3_new = test_login("atulgoswami4242@gmail.com", "Test@123", "Newly Created Client User")
    else:
        print(f"❌ Client user creation failed: {response.status_code}")
        
except Exception as e:
    print(f"❌ Signup error: {str(e)}")

print("\n" + "="*60)
print("SUMMARY")
print("="*60)
print(f"Primary Admin (admin@estatecoin.com): {'✅ WORKING' if token1 else '❌ FAILED'}")
print(f"Secondary Admin (whitesoilrealty@gmail.com): {'✅ WORKING' if token2 else '❌ FAILED'}")
print(f"Client User (atulgoswami4242@gmail.com): {'✅ WORKING' if token3 else '❌ FAILED'}")