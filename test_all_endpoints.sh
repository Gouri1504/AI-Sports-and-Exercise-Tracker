#!/bin/bash

set -e

BASE_URL="http://localhost:8000"
TEST_USER="testuser_$(date +%s)"
TEST_EMAIL="${TEST_USER}@example.com"
TEST_PASS="TestPass123"

echo "================================"
echo "🧪 API ENDPOINT TEST SUITE"
echo "================================"
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

success_count=0
fail_count=0

test_endpoint() {
  local name=$1
  local cmd=$2
  
  echo -e "${BLUE}Testing: $name${NC}"
  
  if output=$(eval "$cmd" 2>&1); then
    if echo "$output" | grep -q '"error"\|"detail":"Not Found"'; then
      echo -e "${RED}❌ FAILED${NC}"
      echo "$output" | head -3
      ((fail_count++))
    else
      echo -e "${GREEN}✅ PASSED${NC}"
      ((success_count++))
    fi
  else
    echo -e "${RED}❌ FAILED (Command Error)${NC}"
    ((fail_count++))
  fi
  echo ""
}

# 1. Health Check
test_endpoint "Health Check" \
  "curl -s -X GET $BASE_URL/health | python -m json.tool"

# 2. API Status
test_endpoint "API Status" \
  "curl -s -X GET $BASE_URL/api/v1/status | python -m json.tool"

# 3. Register User
echo -e "${BLUE}Testing: User Registration${NC}"
REGISTER_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"$TEST_EMAIL\",
    \"username\": \"$TEST_USER\",
    \"password\": \"$TEST_PASS\",
    \"full_name\": \"Test User\"
  }")

if echo "$REGISTER_RESPONSE" | grep -q "access_token"; then
  echo -e "${GREEN}✅ PASSED${NC}"
  ((success_count++))
else
  echo -e "${RED}❌ FAILED${NC}"
  echo "$REGISTER_RESPONSE" | python -m json.tool | head -5
  ((fail_count++))
  exit 1
fi
echo ""

# 4. Login
echo -e "${BLUE}Testing: User Login${NC}"
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d "{
    \"username\": \"$TEST_USER\",
    \"password\": \"$TEST_PASS\"
  }")

TOKEN=$(echo "$LOGIN_RESPONSE" | python -c "import sys, json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null)

if [ -n "$TOKEN" ]; then
  echo -e "${GREEN}✅ PASSED - Got token${NC}"
  echo -e "${YELLOW}Token: ${TOKEN:0:50}...${NC}"
  ((success_count++))
else
  echo -e "${RED}❌ FAILED - No token${NC}"
  ((fail_count++))
  exit 1
fi
echo ""

# 5. Get User Profile
test_endpoint "Get User Profile" \
  "curl -s -X GET $BASE_URL/api/v1/auth/me -H 'Authorization: Bearer $TOKEN' | python -m json.tool"

# 6. Get Workout Types
test_endpoint "Get Workout Types" \
  "curl -s -X GET $BASE_URL/api/v1/workouts/types -H 'Authorization: Bearer $TOKEN' | python -m json.tool"

# 7. Get User Sessions
test_endpoint "Get User Sessions" \
  "curl -s -X GET $BASE_URL/api/v1/workouts/sessions -H 'Authorization: Bearer $TOKEN' | python -m json.tool"

# 8. Get Analytics
test_endpoint "Get Analytics Summary" \
  "curl -s -X GET $BASE_URL/api/v1/analytics/summary -H 'Authorization: Bearer $TOKEN' | python -m json.tool"

# Summary
echo "================================"
echo -e "${GREEN}✅ PASSED: $success_count${NC}"
echo -e "${RED}❌ FAILED: $fail_count${NC}"
echo "================================"

if [ $fail_count -eq 0 ]; then
  echo -e "${GREEN}🎉 ALL TESTS PASSED!${NC}"
  exit 0
else
  echo -e "${RED}❌ SOME TESTS FAILED${NC}"
  exit 1
fi

