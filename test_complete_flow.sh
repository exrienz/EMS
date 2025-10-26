#!/bin/bash

# Test script for complete hierarchy flow
# Tests: Project → Product → Component → Evidence with shareable URLs

set -e  # Exit on error

echo "======================================"
echo "Evidence Management System - Full Test"
echo "======================================"
echo ""

BASE_URL="http://localhost:8000"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if server is running
echo -e "${BLUE}Checking if server is running...${NC}"
if ! curl -s "$BASE_URL/health" > /dev/null; then
    echo -e "${RED}Error: Server is not running at $BASE_URL${NC}"
    echo "Please start the server with: docker compose up -d"
    exit 1
fi
echo -e "${GREEN}✓ Server is running${NC}"
echo ""

# Step 1: Register first user (admin)
echo -e "${BLUE}Step 1: Registering admin user...${NC}"
REGISTER_RESPONSE=$(curl -s -X POST "$BASE_URL/api/auth/register" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=admin@test.com&password=admin12345")

echo "Register response: $REGISTER_RESPONSE"
echo -e "${GREEN}✓ Admin user registered${NC}"
echo ""

# Step 2: Login
echo -e "${BLUE}Step 2: Logging in...${NC}"
TOKEN=$(curl -s -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@test.com&password=admin12345" | jq -r '.access_token')

if [ -z "$TOKEN" ] || [ "$TOKEN" = "null" ]; then
    echo -e "${RED}Error: Failed to get access token${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Logged in successfully${NC}"
echo "Token: ${TOKEN:0:20}..."
echo ""

# Step 3: Verify user is admin
echo -e "${BLUE}Step 3: Verifying admin role...${NC}"
USER_INFO=$(curl -s -X GET "$BASE_URL/api/auth/me" \
  -H "Authorization: Bearer $TOKEN")

USER_ROLE=$(echo $USER_INFO | jq -r '.role')
echo "User info: $USER_INFO"

if [ "$USER_ROLE" != "1" ]; then
    echo -e "${RED}Error: User is not admin (role=$USER_ROLE)${NC}"
    exit 1
fi

echo -e "${GREEN}✓ User is admin (role=1)${NC}"
echo ""

# Step 4: Create Project
echo -e "${BLUE}Step 4: Creating project 'MonthlyVA'...${NC}"
PROJECT_RESPONSE=$(curl -s -X POST "$BASE_URL/api/projects/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "MonthlyVA",
    "description": "Monthly Vulnerability Assessment"
  }')

PROJECT_ID=$(echo $PROJECT_RESPONSE | jq -r '.id')
echo "Project created: $PROJECT_RESPONSE"

if [ -z "$PROJECT_ID" ] || [ "$PROJECT_ID" = "null" ]; then
    echo -e "${RED}Error: Failed to create project${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Project created (ID: $PROJECT_ID)${NC}"
echo ""

# Step 5: Create Product
echo -e "${BLUE}Step 5: Creating product 'SeriMuka'...${NC}"
PRODUCT_RESPONSE=$(curl -s -X POST "$BASE_URL/api/products/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"SeriMuka\",
    \"description\": \"Web Application Product\",
    \"project_id\": $PROJECT_ID
  }")

PRODUCT_ID=$(echo $PRODUCT_RESPONSE | jq -r '.id')
echo "Product created: $PRODUCT_RESPONSE"

if [ -z "$PRODUCT_ID" ] || [ "$PRODUCT_ID" = "null" ]; then
    echo -e "${RED}Error: Failed to create product${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Product created (ID: $PRODUCT_ID)${NC}"
echo ""

# Step 6: Create Component
echo -e "${BLUE}Step 6: Creating component 'Web Server'...${NC}"
COMPONENT_RESPONSE=$(curl -s -X POST "$BASE_URL/api/components/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Web Server\",
    \"description\": \"Production web server\",
    \"host_ip\": \"192.168.1.100\",
    \"product_id\": $PRODUCT_ID
  }")

COMPONENT_ID=$(echo $COMPONENT_RESPONSE | jq -r '.id')
echo "Component created: $COMPONENT_RESPONSE"

if [ -z "$COMPONENT_ID" ] || [ "$COMPONENT_ID" = "null" ]; then
    echo -e "${RED}Error: Failed to create component${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Component created (ID: $COMPONENT_ID)${NC}"
echo ""

# Step 7: Create a test PDF file for evidence upload
echo -e "${BLUE}Step 7: Creating test evidence file (PDF)...${NC}"
TEST_FILE="/tmp/test_evidence.pdf"
# Create a minimal valid PDF file
cat > $TEST_FILE << 'EOF'
%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /MediaBox [0 0 612 792] /Contents 5 0 R >>
endobj
4 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
5 0 obj
<< /Length 55 >>
stream
BT
/F1 12 Tf
100 700 Td
(Test Evidence Document) Tj
ET
endstream
endobj
xref
0 6
0000000000 65535 f
0000000009 00000 n
0000000058 00000 n
0000000115 00000 n
0000000258 00000 n
0000000337 00000 n
trailer
<< /Size 6 /Root 1 0 R >>
startxref
442
%%EOF
EOF
echo -e "${GREEN}✓ Test PDF file created: $TEST_FILE${NC}"
echo ""

# Step 8: Upload Evidence
echo -e "${BLUE}Step 8: Uploading evidence...${NC}"
EVIDENCE_DATE=$(date +%Y-%m-%d)
EVIDENCE_RESPONSE=$(curl -s -X POST "$BASE_URL/api/evidence/" \
  -H "Authorization: Bearer $TOKEN" \
  -F "title=Security Assessment Report" \
  -F "description=Monthly vulnerability assessment findings" \
  -F "evidence_date=$EVIDENCE_DATE" \
  -F "component_id=$COMPONENT_ID" \
  -F "files=@$TEST_FILE")

EVIDENCE_ID=$(echo $EVIDENCE_RESPONSE | jq -r '.id')
SHARE_TOKEN=$(echo $EVIDENCE_RESPONSE | jq -r '.share_token')
SHARE_URL=$(echo $EVIDENCE_RESPONSE | jq -r '.share_url')

echo "Evidence uploaded: $EVIDENCE_RESPONSE"

if [ -z "$EVIDENCE_ID" ] || [ "$EVIDENCE_ID" = "null" ]; then
    echo -e "${RED}Error: Failed to upload evidence${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Evidence uploaded (ID: $EVIDENCE_ID)${NC}"
echo ""

# Step 9: Test Share URL
echo -e "${BLUE}Step 9: Testing shareable URL...${NC}"
echo "Share Token: $SHARE_TOKEN"
echo "Share URL: $SHARE_URL"
echo ""

SHARE_DATA=$(curl -s -X GET "$BASE_URL/api/share/$SHARE_TOKEN")
SHARE_TITLE=$(echo $SHARE_DATA | jq -r '.title')

if [ "$SHARE_TITLE" = "Security Assessment Report" ]; then
    echo -e "${GREEN}✓ Share URL works! Public access successful${NC}"
    echo "Share data: $SHARE_DATA"
else
    echo -e "${RED}Error: Share URL failed${NC}"
    exit 1
fi
echo ""

# Step 10: Verify Hierarchy
echo -e "${BLUE}Step 10: Verifying complete hierarchy...${NC}"

# List all entities
PROJECTS=$(curl -s -X GET "$BASE_URL/api/projects/" -H "Authorization: Bearer $TOKEN" | jq -r 'length')
PRODUCTS=$(curl -s -X GET "$BASE_URL/api/products/" -H "Authorization: Bearer $TOKEN" | jq -r 'length')
COMPONENTS=$(curl -s -X GET "$BASE_URL/api/components/" -H "Authorization: Bearer $TOKEN" | jq -r 'length')
EVIDENCE=$(curl -s -X GET "$BASE_URL/api/evidence/" -H "Authorization: Bearer $TOKEN" | jq -r 'length')

echo "Statistics:"
echo "  - Projects: $PROJECTS"
echo "  - Products: $PRODUCTS"
echo "  - Components: $COMPONENTS"
echo "  - Evidence: $EVIDENCE"
echo ""

if [ "$PROJECTS" -ge "1" ] && [ "$PRODUCTS" -ge "1" ] && [ "$COMPONENTS" -ge "1" ] && [ "$EVIDENCE" -ge "1" ]; then
    echo -e "${GREEN}✓ Complete hierarchy verified!${NC}"
else
    echo -e "${RED}Error: Incomplete hierarchy${NC}"
    exit 1
fi
echo ""

# Step 11: Test filtering
echo -e "${BLUE}Step 11: Testing filters...${NC}"

# Get evidence by project
PROJECT_EVIDENCE=$(curl -s -X GET "$BASE_URL/api/evidence/?project_id=$PROJECT_ID" \
  -H "Authorization: Bearer $TOKEN" | jq -r 'length')

echo "Evidence in project MonthlyVA: $PROJECT_EVIDENCE"

if [ "$PROJECT_EVIDENCE" -ge "1" ]; then
    echo -e "${GREEN}✓ Filtering works!${NC}"
else
    echo -e "${RED}Error: Filtering failed${NC}"
    exit 1
fi
echo ""

# Summary
echo "======================================"
echo -e "${GREEN}ALL TESTS PASSED! ✓${NC}"
echo "======================================"
echo ""
echo "Test Summary:"
echo "  ✓ User registration and login"
echo "  ✓ Admin role assignment"
echo "  ✓ Project creation"
echo "  ✓ Product creation"
echo "  ✓ Component creation"
echo "  ✓ Evidence upload with date"
echo "  ✓ Shareable URL generation"
echo "  ✓ Public access (no auth)"
echo "  ✓ Complete hierarchy"
echo "  ✓ Filtering by project"
echo ""
echo "Shareable URL for testing:"
echo -e "${BLUE}$SHARE_URL${NC}"
echo ""
echo "You can:"
echo "  1. Open the share URL in a browser (no login required)"
echo "  2. Login at http://localhost:8000/login with:"
echo "     Email: admin@test.com"
echo "     Password: admin12345"
echo "  3. Navigate through: Dashboard → Projects → Products → Components → Evidence"
echo ""
echo "Cleanup (optional):"
echo "  docker compose down -v  # Remove all data"
echo ""
