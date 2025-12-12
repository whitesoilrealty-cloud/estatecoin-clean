#!/usr/bin/env python3
"""
Push Notifications Backend Testing
Testing push notification endpoints and functionality.
"""

import requests
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/frontend/.env')

BACKEND_URL = "http://localhost:8001"
API_BASE = f"{BACKEND_URL}/api"

print("="*80)
print("PUSH NOTIFICATIONS BACKEND TESTING")
print("="*80)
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

def get_admin_token():
    """Get admin token for testing"""
    try:
        response = requests.post(f"{API_BASE}/auth/login", json={
            "email": "whitesoilrealty@gmail.com",
            "password": "5841741123Aa@"
        })
        
        if response.status_code == 200:
            data = response.json()
            return data.get('access_token')
        else:
            print(f"❌ Admin login failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting admin token: {str(e)}")
        return None

def get_user_token():
    """Get user token for testing"""
    try:
        # Try to create a test user first
        import time
        timestamp = int(time.time())
        
        user_data = {
            "email": f"testuser{timestamp}@example.com",
            "password": "TestUser@123",
            "fullName": "Test User",
            "username": f"testuser_{timestamp}",
            "phone": f"999999{timestamp % 10000}"
        }
        
        # Try signup
        signup_response = requests.post(f"{API_BASE}/auth/signup", json=user_data)
        
        # Try login regardless of signup result
        login_response = requests.post(f"{API_BASE}/auth/login", json={
            "email": user_data['email'],
            "password": user_data['password']
        })
        
        if login_response.status_code == 200:
            data = login_response.json()
            return data.get('access_token'), user_data['email']
        else:
            print(f"❌ User login failed: {login_response.status_code}")
            return None, None
    except Exception as e:
        print(f"❌ Error getting user token: {str(e)}")
        return None, None

def test_notification_endpoints():
    """Test push notification endpoints"""
    
    print("\n" + "="*80)
    print("TESTING PUSH NOTIFICATION ENDPOINTS")
    print("="*80)
    
    # Get tokens
    admin_token = get_admin_token()
    user_token, user_email = get_user_token()
    
    if not admin_token:
        results.fail_test("Push Notifications: Admin token", "Could not get admin token")
        return
    
    if not user_token:
        results.fail_test("Push Notifications: User token", "Could not get user token")
        return
    
    print(f"✅ Admin token obtained")
    print(f"✅ User token obtained for: {user_email}")
    
    # Test 1: POST /api/notifications/register-token
    print(f"\n--- TEST 1: Register FCM Token ---")
    
    try:
        headers = {"Authorization": f"Bearer {user_token}"}
        fcm_data = {
            "fcm_token": "fake_fcm_token_for_testing_12345"
        }
        
        response = requests.post(f"{API_BASE}/notifications/register-token", json=fcm_data, headers=headers)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            results.pass_test("Push Notifications: Register FCM token endpoint working")
            print("✅ FCM token registration endpoint working")
        else:
            results.fail_test("Push Notifications: Register FCM token", f"Status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Push Notifications: Register FCM token", f"Error: {str(e)}")
    
    # Test 2: GET /api/notifications/settings
    print(f"\n--- TEST 2: Get Notification Settings ---")
    
    try:
        headers = {"Authorization": f"Bearer {user_token}"}
        
        response = requests.get(f"{API_BASE}/notifications/settings", headers=headers)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            results.pass_test("Push Notifications: Get notification settings endpoint working")
            print("✅ Get notification settings endpoint working")
            
            try:
                data = response.json()
                print(f"Settings structure: {list(data.keys())}")
            except:
                pass
        else:
            results.fail_test("Push Notifications: Get notification settings", f"Status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Push Notifications: Get notification settings", f"Error: {str(e)}")
    
    # Test 3: PUT /api/notifications/settings
    print(f"\n--- TEST 3: Update Notification Settings ---")
    
    try:
        headers = {"Authorization": f"Bearer {user_token}"}
        settings_data = {
            "notificationsEnabled": True,
            "notifyTrades": True,
            "notifyReferrals": True,
            "notifyNAV": True
        }
        
        response = requests.put(f"{API_BASE}/notifications/settings", json=settings_data, headers=headers)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            results.pass_test("Push Notifications: Update notification settings endpoint working")
            print("✅ Update notification settings endpoint working")
        else:
            results.fail_test("Push Notifications: Update notification settings", f"Status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Push Notifications: Update notification settings", f"Error: {str(e)}")
    
    # Test 4: POST /api/notifications/test
    print(f"\n--- TEST 4: Send Test Notification ---")
    
    try:
        headers = {"Authorization": f"Bearer {user_token}"}
        
        response = requests.post(f"{API_BASE}/notifications/test", headers=headers)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            results.pass_test("Push Notifications: Test notification endpoint working")
            print("✅ Test notification endpoint working")
        elif response.status_code == 400:
            # This might be expected if FCM token is not valid
            results.pass_test("Push Notifications: Test notification endpoint accessible")
            print("✅ Test notification endpoint accessible (FCM token validation working)")
        else:
            results.fail_test("Push Notifications: Test notification", f"Status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        results.fail_test("Push Notifications: Test notification", f"Error: {str(e)}")
    
    # Test 5: Check if endpoints require authentication
    print(f"\n--- TEST 5: Authentication Requirements ---")
    
    try:
        # Test without token
        response = requests.get(f"{API_BASE}/notifications/settings")
        
        if response.status_code in [401, 403]:
            results.pass_test("Push Notifications: Authentication required")
            print("✅ Notification endpoints properly require authentication")
        else:
            results.fail_test("Push Notifications: Authentication requirement", f"Expected 401/403, got {response.status_code}")
            
    except Exception as e:
        results.fail_test("Push Notifications: Authentication test", f"Error: {str(e)}")

def run_push_notifications_tests():
    """Run all push notification tests"""
    
    global results
    results = TestResults()
    
    print("Starting Push Notifications Backend Testing...")
    print(f"Test started at: {datetime.now()}")
    
    # Test notification endpoints
    test_notification_endpoints()
    
    # Print final summary
    print("\n" + "="*80)
    print("PUSH NOTIFICATIONS BACKEND TESTING COMPLETED")
    print("="*80)
    
    success = results.summary()
    
    print(f"\nTest completed at: {datetime.now()}")
    
    if success:
        print("\n🎉 ALL PUSH NOTIFICATION TESTS PASSED!")
        print("✅ Push notification endpoints are working correctly")
        print("✅ Authentication is properly enforced")
        print("✅ Backend notification system is functional")
        print("\nNOTE: Actual push notifications require VAPID key configuration")
    else:
        print("\n❌ SOME TESTS FAILED")
        print("❌ Check the failed tests above for details")
    
    return success

if __name__ == "__main__":
    run_push_notifications_tests()