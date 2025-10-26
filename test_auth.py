#!/usr/bin/env python3
"""Test authentication flow"""
import requests
import json

BASE_URL = "http://localhost:8000"

print("=" * 60)
print("TESTING AUTHENTICATION FLOW")
print("=" * 60)

# Step 1: Register
print("\n1. REGISTERING USER...")
register_data = {
    "email": "testuser@example.com",
    "password": "MyPassword123"
}

register_response = requests.post(
    f"{BASE_URL}/api/auth/register",
    data=register_data
)

print(f"Status: {register_response.status_code}")
print(f"Response: {json.dumps(register_response.json(), indent=2)}")

if register_response.status_code != 201:
    print("❌ Registration failed!")
    exit(1)

user_data = register_response.json()
print(f"✅ User registered: {user_data['email']} (Role: {user_data['role']})")

# Step 2: Login
print("\n2. LOGGING IN...")
login_data = {
    "username": "testuser@example.com",
    "password": "MyPassword123"
}

login_response = requests.post(
    f"{BASE_URL}/api/auth/login",
    data=login_data,
    headers={"Content-Type": "application/x-www-form-urlencoded"}
)

print(f"Status: {login_response.status_code}")
if login_response.status_code != 200:
    print(f"❌ Login failed: {login_response.text}")
    exit(1)

tokens = login_response.json()
access_token = tokens["access_token"]
print(f"✅ Login successful! Token: {access_token[:50]}...")

# Step 3: Get user info
print("\n3. FETCHING USER INFO...")
me_response = requests.get(
    f"{BASE_URL}/api/auth/me",
    headers={"Authorization": f"Bearer {access_token}"}
)

print(f"Status: {me_response.status_code}")
print(f"Response: {me_response.text}")

if me_response.status_code == 200:
    user_info = me_response.json()
    print(f"✅ Successfully fetched user info: {user_info['email']}")
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
else:
    print(f"❌ Failed to fetch user info")
    print("=" * 60)
    print(f"❌ TEST FAILED AT STEP 3")
    print("=" * 60)
