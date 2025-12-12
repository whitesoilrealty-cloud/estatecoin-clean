#!/usr/bin/env python3
"""
Focused Deposit and Withdrawal System Testing
"""

import requests
import json
import time

API_BASE = "http://localhost:8001/api"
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
        print(f"DEPOSIT/WITHDRAWAL TEST SUMMARY: {self.passed}/{total} tests passed")
        print(f"{'='*60}")
        if self.errors:
            print("FAILURES:")
            for error in self.errors:
                print(f"  - {error}")
        return self.failed == 0

def test_deposit_withdrawal_system():
    """Test complete deposit and withdrawal system"""
    results = TestResults()
    
    print("Testing Deposit and Withdrawal System...")
    print("="*60)
    
    # Create test user
    timestamp = str(int(time.time()))
    test_user = {
        "email": f"depwithuser{timestamp}@example.com",
        "username": f"depwithuser{timestamp}",
        "password": "SecurePass123!",
        "fullName": "Deposit Withdrawal Test User",
        "phone": f"987654{timestamp[-4:]}"
    }
    
    try:
        response = requests.post(f"{API_BASE}/auth/signup", json=test_user)
        if response.status_code == 200:
            data = response.json()
            user_token = data['access_token']
            user_id = data['user']['id']
            results.pass_test("Create test user")
        else:
            results.fail_test("Create test user", f"Status code: {response.status_code}")
            return results.summary()
    except Exception as e:
        results.fail_test("Create test user", f"Error: {str(e)}")
        return results.summary()
    
    headers = {"Authorization": f"Bearer {user_token}"}
    
    # Test deposit request
    try:
        response = requests.post(f"{API_BASE}/deposits/request", 
                               params={"amount": 5000, "transaction_reference": "TEST_DEP_123"}, 
                               headers=headers)
        if response.status_code == 200:
            data = response.json()
            if data.get('success') and 'deposit_id' in data:
                deposit_id = data['deposit_id']
                results.pass_test("Create deposit request")
            else:
                results.fail_test("Create deposit request", "Invalid response structure")
                return results.summary()
        else:
            results.fail_test("Create deposit request", f"Status code: {response.status_code}")
            return results.summary()
    except Exception as e:
        results.fail_test("Create deposit request", f"Error: {str(e)}")
        return results.summary()
    
    # Login as admin
    try:
        admin_login = {"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
        response = requests.post(f"{API_BASE}/auth/login", json=admin_login)
        if response.status_code == 200:
            data = response.json()
            admin_token = data['access_token']
            results.pass_test("Admin login")
        else:
            results.fail_test("Admin login", f"Status code: {response.status_code}")
            return results.summary()
    except Exception as e:
        results.fail_test("Admin login", f"Error: {str(e)}")
        return results.summary()
    
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Get user balance before approval
    try:
        response = requests.get(f"{API_BASE}/auth/me", headers=headers)
        if response.status_code == 200:
            balance_before = response.json().get('balance', 0)
            results.pass_test("Get user balance before approval")
        else:
            results.fail_test("Get user balance before approval", f"Status code: {response.status_code}")
            return results.summary()
    except Exception as e:
        results.fail_test("Get user balance before approval", f"Error: {str(e)}")
        return results.summary()
    
    # Approve deposit
    try:
        response = requests.post(f"{API_BASE}/admin/deposits/{deposit_id}/confirm", 
                               params={"admin_notes": "Test approval"}, 
                               headers=admin_headers)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                results.pass_test("Admin approve deposit")
            else:
                results.fail_test("Admin approve deposit", "Invalid response")
                return results.summary()
        else:
            results.fail_test("Admin approve deposit", f"Status code: {response.status_code}")
            return results.summary()
    except Exception as e:
        results.fail_test("Admin approve deposit", f"Error: {str(e)}")
        return results.summary()
    
    # Verify balance increased
    try:
        response = requests.get(f"{API_BASE}/auth/me", headers=headers)
        if response.status_code == 200:
            balance_after = response.json().get('balance', 0)
            expected_balance = balance_before + 5000
            if abs(balance_after - expected_balance) < 0.01:
                results.pass_test("User balance increased after deposit approval")
            else:
                results.fail_test("User balance increased after deposit approval", 
                                f"Expected {expected_balance}, got {balance_after}")
        else:
            results.fail_test("Verify balance after approval", f"Status code: {response.status_code}")
    except Exception as e:
        results.fail_test("Verify balance after approval", f"Error: {str(e)}")
    
    # Configure payment details for withdrawal
    payment_details = {
        "bankAccountNumber": "123456789012345",
        "bankIfscCode": "HDFC0000002",
        "bankAccountHolderName": "Deposit Withdrawal Test User",
        "bankName": "HDFC Bank"
    }
    
    try:
        response = requests.post(f"{API_BASE}/user/payment-details", json=payment_details, headers=headers)
        if response.status_code == 200:
            results.pass_test("Configure payment details for withdrawal")
        else:
            results.fail_test("Configure payment details for withdrawal", f"Status code: {response.status_code}")
    except Exception as e:
        results.fail_test("Configure payment details for withdrawal", f"Error: {str(e)}")
    
    # Test withdrawal request
    try:
        response = requests.post(f"{API_BASE}/withdrawals/request", 
                               params={
                                   "amount": 1000, 
                                   "payment_method": "bank", 
                                   "use_saved_payment_details": True
                               }, 
                               headers=headers)
        if response.status_code == 200:
            data = response.json()
            if data.get('success') and 'withdrawal_id' in data:
                withdrawal_id = data['withdrawal_id']
                results.pass_test("Create withdrawal request")
            else:
                results.fail_test("Create withdrawal request", "Invalid response structure")
        else:
            results.fail_test("Create withdrawal request", f"Status code: {response.status_code}")
    except Exception as e:
        results.fail_test("Create withdrawal request", f"Error: {str(e)}")
    
    # Get pending withdrawals (admin)
    try:
        response = requests.get(f"{API_BASE}/admin/withdrawals/pending", headers=admin_headers)
        if response.status_code == 200:
            withdrawals = response.json()
            if isinstance(withdrawals, list):
                results.pass_test("Get pending withdrawals (admin)")
            else:
                results.fail_test("Get pending withdrawals (admin)", "Response is not a list")
        else:
            results.fail_test("Get pending withdrawals (admin)", f"Status code: {response.status_code}")
    except Exception as e:
        results.fail_test("Get pending withdrawals (admin)", f"Error: {str(e)}")
    
    # Approve withdrawal
    if 'withdrawal_id' in locals():
        try:
            # Get balance before withdrawal approval
            response = requests.get(f"{API_BASE}/auth/me", headers=headers)
            balance_before_withdrawal = response.json().get('balance', 0) if response.status_code == 200 else 0
            
            response = requests.post(f"{API_BASE}/admin/withdrawals/{withdrawal_id}/confirm", 
                                   params={"admin_notes": "Test withdrawal approval"}, 
                                   headers=admin_headers)
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    results.pass_test("Admin approve withdrawal")
                    
                    # Verify balance decreased
                    response = requests.get(f"{API_BASE}/auth/me", headers=headers)
                    if response.status_code == 200:
                        balance_after_withdrawal = response.json().get('balance', 0)
                        expected_balance = balance_before_withdrawal - 1000
                        if abs(balance_after_withdrawal - expected_balance) < 0.01:
                            results.pass_test("User balance decreased after withdrawal approval")
                        else:
                            results.fail_test("User balance decreased after withdrawal approval", 
                                            f"Expected {expected_balance}, got {balance_after_withdrawal}")
                else:
                    results.fail_test("Admin approve withdrawal", "Invalid response")
            else:
                results.fail_test("Admin approve withdrawal", f"Status code: {response.status_code}")
        except Exception as e:
            results.fail_test("Admin approve withdrawal", f"Error: {str(e)}")
    
    return results.summary()

if __name__ == "__main__":
    test_deposit_withdrawal_system()