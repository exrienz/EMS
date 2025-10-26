#!/bin/bash

echo "=== Testing Authentication Flow ==="
echo ""

# Test 1: Register first user (should become admin)
echo "1. Registering first user (should become admin)..."
REGISTER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=admin@test.com&password=testpass123")
echo "Response: $REGISTER_RESPONSE"
echo ""

# Test 2: Login with the registered user
echo "2. Logging in with registered user..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@test.com&password=testpass123" \
  -c cookies.txt)
echo "Response: $LOGIN_RESPONSE"
ACCESS_TOKEN=$(echo $LOGIN_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null)
echo "Access Token: ${ACCESS_TOKEN:0:50}..."
echo ""

# Test 3: Get current user info
echo "3. Getting current user info with access token..."
USER_INFO=$(curl -s -X GET http://localhost:8000/api/auth/me \
  -H "Authorization: Bearer $ACCESS_TOKEN")
echo "Response: $USER_INFO"
echo ""

# Test 4: Test token refresh
echo "4. Testing token refresh..."
REFRESH_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/refresh \
  -b cookies.txt \
  -c cookies.txt)
echo "Response: $REFRESH_RESPONSE"
NEW_ACCESS_TOKEN=$(echo $REFRESH_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null)
echo "New Access Token: ${NEW_ACCESS_TOKEN:0:50}..."
echo ""

# Test 5: Test logout
echo "5. Testing logout..."
LOGOUT_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/logout \
  -b cookies.txt)
echo "Response: $LOGOUT_RESPONSE"
echo ""

# Test 6: Register second user (should be guest with is_approved=false)
echo "6. Registering second user (should be guest)..."
REGISTER2_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=guest@test.com&password=testpass123")
echo "Response: $REGISTER2_RESPONSE"
echo ""

# Test 7: Try to login with unapproved user
echo "7. Attempting to login with unapproved guest user..."
LOGIN2_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=guest@test.com&password=testpass123")
echo "Response: $LOGIN2_RESPONSE"
echo ""

# Cleanup
rm -f cookies.txt

echo "=== Authentication Flow Tests Complete ==="
