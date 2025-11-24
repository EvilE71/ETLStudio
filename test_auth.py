"""
Test Authentication System
"""

import requests
import json

BASE_URL = "http://localhost:5001"

def test_authentication():
    """Test login flow"""
    print("=" * 60)
    print("Testing ETL Studio Authentication")
    print("=" * 60)
    
    # Test 1: Access protected route without login (should redirect)
    print("\n1. Test: Access dashboard without login")
    response = requests.get(f"{BASE_URL}/", allow_redirects=False)
    print(f"   Status: {response.status_code}")
    print(f"   Expected: 302 (redirect to login)")
    assert response.status_code == 302, "Should redirect to login"
    print("   PASS")
    
    # Test 2: Login with correct credentials
    print("\n2. Test: Login with correct credentials")
    session = requests.Session()
    response = session.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": "erwin.schmidt@invest-it.nl",
            "password": "ChangeMeNow123!"
        }
    )
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    assert response.status_code == 200, "Should login successfully"
    assert response.json()['success'] == True, "Should return success"
    print("   PASS")
    
    # Test 3: Access protected route with valid session
    print("\n3. Test: Access dashboard with valid session")
    response = session.get(f"{BASE_URL}/")
    print(f"   Status: {response.status_code}")
    assert response.status_code == 200, "Should access dashboard"
    print("   PASS")
    
    # Test 4: Get current user info
    print("\n4. Test: Get current user info")
    response = session.get(f"{BASE_URL}/api/auth/me")
    print(f"   Status: {response.status_code}")
    user = response.json()
    print(f"   User: {user['email']} ({user['role']})")
    assert user['role'] == 'platform_owner', "Should have platform_owner role"
    print("   PASS")
    
    # Test 5: Login with wrong password
    print("\n5. Test: Login with wrong password")
    response = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "email": "erwin.schmidt@invest-it.nl",
            "password": "WrongPassword123"
        }
    )
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    assert response.status_code == 401, "Should fail authentication"
    print("   PASS")
    
    # Test 6: Logout
    print("\n6. Test: Logout")
    response = session.post(f"{BASE_URL}/api/auth/logout")
    print(f"   Status: {response.status_code}")
    assert response.status_code == 200, "Should logout successfully"
    print("   PASS")
    
    # Test 7: Access protected route after logout
    print("\n7. Test: Access dashboard after logout")
    response = session.get(f"{BASE_URL}/", allow_redirects=False)
    print(f"   Status: {response.status_code}")
    assert response.status_code == 302, "Should redirect to login"
    print("   PASS")
    
    print("\n" + "=" * 60)
    print("ALL TESTS PASSED")
    print("=" * 60)

if __name__ == '__main__':
    try:
        test_authentication()
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        import traceback
        traceback.print_exc()
