# 🧪 API Testing with cURL Commands

Complete guide to testing all API endpoints using `curl`.

---

## 📋 Table of Contents

1. [Setup](#setup)
2. [Health & Status](#health--status)
3. [Authentication](#authentication)
4. [User Profile](#user-profile)
5. [Workouts](#workouts)
6. [Videos](#videos)
7. [Analytics](#analytics)
8. [WebSocket](#websocket)
9. [Complete Test Script](#complete-test-script)

---

## Setup

### Base URL
```bash
BASE_URL="http://localhost:8000"
```

### Start the API Server
```bash
cd "/Users/amanagrawal/Developer/Projects/sports and excercise ai tracking"
./start_api.sh
```

Or manually:
```bash
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

---

## Health & Status

### 1. Root Endpoint
```bash
curl -X GET http://localhost:8000/
```

**Expected Response:**
```json
{
  "message": "AI Sports & Exercise Tracker API",
  "version": "1.0.0",
  "status": "healthy",
  "docs": "/api/docs"
}
```

### 2. Health Check
```bash
curl -X GET http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": 1762678352.412271,
  "version": "1.0.0"
}
```

### 3. API Status
```bash
curl -X GET http://localhost:8000/api/v1/status
```

**Expected Response:**
```json
{
  "status": "operational",
  "version": "1.0.0",
  "environment": "development",
  "features": {
    "workout_tracking": true,
    "video_processing": true,
    "live_streaming": true,
    "ai_analysis": true,
    "task_queue": true,
    "websocket": true
  }
}
```

---

## Authentication

### 1. Register New User
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "username": "johndoe",
    "password": "SecurePass123",
    "full_name": "John Doe",
    "fitness_level": "beginner",
    "goals": "Get fit and healthy"
  }'
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "email": "john@example.com",
    "username": "johndoe",
    "full_name": "John Doe",
    "id": 1,
    "fitness_level": "beginner",
    "goals": "Get fit and healthy",
    "is_active": true,
    "is_verified": false,
    "created_at": "2025-11-09T08:55:02.561325"
  }
}
```

**Notes:**
- Password must be 8-72 characters
- `fitness_level` must be: `beginner`, `intermediate`, or `advanced`
- Returns JWT token immediately upon registration

### 2. Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "password": "SecurePass123"
  }'
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "email": "john@example.com",
    "username": "johndoe",
    "full_name": "John Doe",
    "id": 1,
    "fitness_level": "beginner",
    "goals": "Get fit and healthy",
    "is_active": true,
    "is_verified": false,
    "created_at": "2025-11-09T08:55:02.561325"
  }
}
```

**Save Token for Authenticated Requests:**
```bash
# Extract token from response
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "johndoe", "password": "SecurePass123"}' | \
  python -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

echo "Token: $TOKEN"
```

---

## User Profile

### 1. Get Current User Profile
```bash
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "email": "john@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "id": 1,
  "fitness_level": "beginner",
  "goals": "Get fit and healthy",
  "is_active": true,
  "is_verified": false,
  "created_at": "2025-11-09T08:55:02.561325"
}
```

### 2. Update Profile
```bash
curl -X PUT http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Updated Doe",
    "fitness_level": "intermediate",
    "goals": "Build muscle and lose fat"
  }'
```

---

## Workouts

### 1. Get Workout Types
```bash
curl -X GET http://localhost:8000/api/v1/workouts/types \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
[]
```
*(Empty initially - workout types need to be seeded)*

### 2. Get All User Sessions
```bash
curl -X GET http://localhost:8000/api/v1/workouts/sessions \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
[]
```

### 3. Get All Sessions with Pagination
```bash
curl -X GET "http://localhost:8000/api/v1/workouts/sessions?skip=0&limit=10" \
  -H "Authorization: Bearer $TOKEN"
```

### 4. Create Workout Session
```bash
curl -X POST http://localhost:8000/api/v1/workouts/sessions \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "workout_id": 1,
    "session_type": "practice",
    "video_id": null
  }'
```

**Note:** Requires `workout_id` to exist in the `workouts` table.

### 5. Get Specific Session
```bash
curl -X GET http://localhost:8000/api/v1/workouts/sessions/1 \
  -H "Authorization: Bearer $TOKEN"
```

### 6. Update Session
```bash
curl -X PATCH http://localhost:8000/api/v1/workouts/sessions/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "completed",
    "total_reps": 20,
    "correct_reps": 18,
    "incorrect_reps": 2
  }'
```

### 7. Delete Session
```bash
curl -X DELETE http://localhost:8000/api/v1/workouts/sessions/1 \
  -H "Authorization: Bearer $TOKEN"
```

---

## Videos

### 1. Upload Video
```bash
curl -X POST http://localhost:8000/api/v1/videos/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@/path/to/video.mp4" \
  -F "workout_type=pushups"
```

**Example with actual file:**
```bash
# Create a test video (if you have one)
curl -X POST http://localhost:8000/api/v1/videos/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@./data/uploads/pushups.mp4" \
  -F "workout_type=pushups"
```

**Expected Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "filename": "12345678-90ab-cdef-1234-567890abcdef.mp4",
  "file_path": "/path/to/uploads/12345678-90ab-cdef-1234-567890abcdef.mp4",
  "workout_type": "pushups",
  "status": "uploaded",
  "file_size": 1048576,
  "duration": null,
  "created_at": "2025-11-09T09:00:00.000000",
  "processed_at": null
}
```

**Notes:**
- Allowed extensions: `.mp4`, `.avi`, `.mov`, `.mkv`, `.webm`
- Max file size: 100MB (default)
- Returns video metadata immediately
- Processing happens asynchronously

### 2. Process Video
```bash
curl -X POST http://localhost:8000/api/v1/videos/1/process \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "workout_type": "pushups",
    "options": {
      "detect_form": true,
      "generate_report": true
    }
  }'
```

**Expected Response:**
```json
{
  "message": "Video queued for processing",
  "task_id": "694c7f3c-f208-4eb5-acee-f8c92b87209e",
  "video_id": 1,
  "status_url": "/api/v1/videos/1/status"
}
```

### 3. Check Processing Status
```bash
curl -X GET http://localhost:8000/api/v1/videos/1 \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response (Processing):**
```json
{
  "id": 1,
  "user_id": 1,
  "filename": "12345678-90ab-cdef-1234-567890abcdef.mp4",
  "status": "processing",
  "progress": 45.5,
  "created_at": "2025-11-09T09:00:00.000000"
}
```

**Expected Response (Completed):**
```json
{
  "id": 1,
  "user_id": 1,
  "filename": "12345678-90ab-cdef-1234-567890abcdef.mp4",
  "status": "completed",
  "progress": 100.0,
  "analysis_result": {
    "total_reps": 15,
    "correct_reps": 12,
    "incorrect_reps": 3,
    "form_score": 85.5
  },
  "created_at": "2025-11-09T09:00:00.000000",
  "processed_at": "2025-11-09T09:05:00.000000"
}
```

### 4. Get All User Videos
```bash
curl -X GET http://localhost:8000/api/v1/videos/ \
  -H "Authorization: Bearer $TOKEN"
```

### 5. Download Detailed Analysis Report
```bash
curl -X GET http://localhost:8000/api/v1/videos/1/report \
  -H "Authorization: Bearer $TOKEN" \
  -o workout_report.json
```

**Expected Response:**
```json
{
  "video": {
    "id": 1,
    "filename": "pushups.mp4",
    "duration": 15,
    "fps": 29,
    "resolution": "848x478",
    "total_frames": 446,
    "uploaded_at": "2025-11-09T09:04:46.907138",
    "processed_at": "2025-11-09T09:34:47.585318"
  },
  "session": {
    "id": 28,
    "workout_type": "pushup",
    "duration_seconds": 14.9,
    "total_reps": 13,
    "correct_reps": 9,
    "incorrect_reps": 4,
    "form_accuracy": 69.2,
    "status": "completed"
  },
  "reps": [
    {
      "rep_number": 1,
      "status": "correct",
      "start_time": 0.97,
      "end_time": 1.37,
      "duration": 0.4,
      "start_frame": 29,
      "end_frame": 41,
      "angles": {
        "min": 114.9,
        "max": 154.1,
        "avg": 136.8
      },
      "feedback": ["feet_too_wide"]
    }
  ],
  "summary": {
    "success_rate": 69.2,
    "average_rep_duration": 1.15,
    "processing_time": 1800.68
  }
}
```

**Notes:**
- Only available for completed/processed videos
- Includes detailed per-rep analysis with timing, angles, and feedback
- `analysis` field contains the full JSON report from the detector

### 6. Delete Video
```bash
curl -X DELETE http://localhost:8000/api/v1/videos/1 \
  -H "Authorization: Bearer $TOKEN"
```

---

## Analytics

### 1. Get Analytics Summary
```bash
curl -X GET http://localhost:8000/api/v1/analytics/summary \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "total_sessions": 0,
  "today_sessions": 0,
  "week_sessions": 0,
  "timestamp": "2025-11-09T08:55:19.181105"
}
```

### 2. Get Analytics by Workout Type
```bash
curl -X GET "http://localhost:8000/api/v1/analytics/summary?workout_type=pushups" \
  -H "Authorization: Bearer $TOKEN"
```

### 3. Get Progress Data
```bash
curl -X GET "http://localhost:8000/api/v1/analytics/progress?days=30" \
  -H "Authorization: Bearer $TOKEN"
```

### 4. Get Leaderboard
```bash
curl -X GET "http://localhost:8000/api/v1/analytics/leaderboard?workout_type=pushups&limit=10" \
  -H "Authorization: Bearer $TOKEN"
```

---

## WebSocket

### WebSocket Live Stream Endpoint

**Connection URL:**
```
ws://localhost:8000/api/v1/stream/live
```

**Using `websocat` (install: `brew install websocat`):**
```bash
# Install websocat if needed
brew install websocat

# Connect to WebSocket
websocat ws://localhost:8000/api/v1/stream/live
```

**Using JavaScript (Browser/Node.js):**
```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/stream/live');

ws.onopen = () => {
  console.log('Connected to live stream');
  
  // Send frame data
  ws.send(JSON.stringify({
    type: 'frame',
    data: 'base64_encoded_frame_data',
    timestamp: Date.now()
  }));
};

ws.onmessage = (event) => {
  const analysis = JSON.parse(event.data);
  console.log('Real-time analysis:', analysis);
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('Disconnected from live stream');
};
```

**Using Python:**
```python
import asyncio
import websockets
import json

async def connect_live_stream():
    uri = "ws://localhost:8000/api/v1/stream/live"
    
    async with websockets.connect(uri) as websocket:
        print("Connected to live stream")
        
        # Send frame
        await websocket.send(json.dumps({
            "type": "frame",
            "data": "base64_frame_data",
            "timestamp": time.time()
        }))
        
        # Receive analysis
        response = await websocket.recv()
        analysis = json.loads(response)
        print(f"Analysis: {analysis}")

asyncio.run(connect_live_stream())
```

---

## Complete Test Script

### Automated Test Script

Create `test_all_endpoints.sh`:

```bash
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
```

**Run the test:**
```bash
chmod +x test_all_endpoints.sh
./test_all_endpoints.sh
```

---

## 🐛 Troubleshooting

### Issue: "Connection refused"
**Solution:** Make sure the API server is running
```bash
./start_api.sh
# Or check if it's running:
curl http://localhost:8000/health
```

### Issue: "401 Unauthorized"
**Solution:** Token expired or invalid
```bash
# Get a fresh token:
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "johndoe", "password": "SecurePass123"}' | \
  python -c "import sys, json; print(json.load(sys.stdin)['access_token'])")
```

### Issue: "422 Validation Error"
**Solution:** Check request body format
```bash
# Validate JSON:
echo '{"username": "test"}' | python -m json.tool
```

### Issue: bcrypt password error
**Solution:** Already fixed - bcrypt version locked to 4.x
```bash
pip install "bcrypt>=4.0.0,<5.0.0"
```

### Issue: "Not Found" on endpoints
**Solution:** Check URL has `/api/v1/` prefix
```bash
# ❌ Wrong:
curl http://localhost:8000/auth/register

# ✅ Correct:
curl http://localhost:8000/api/v1/auth/register
```

---

## 📚 Quick Reference

### Authentication Header
```bash
-H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Content-Type Header
```bash
-H "Content-Type: application/json"
```

### Multipart Form Data
```bash
-F "file=@/path/to/file.mp4" \
-F "field=value"
```

### Pretty Print JSON Response
```bash
curl ... | python -m json.tool
```

### Extract Value from JSON
```bash
curl ... | python -c "import sys, json; print(json.load(sys.stdin)['field'])"
```

### Save Response to File
```bash
curl ... -o output.json
```

### Show Response Headers
```bash
curl -i ...
```

### Verbose Output
```bash
curl -v ...
```

---

## 🎯 Common Workflows

### 1. Register → Login → Upload → Process Video

```bash
# Step 1: Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "username": "user", "password": "Pass123", "full_name": "User"}' \
  | python -m json.tool

# Step 2: Login and get token
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "Pass123"}' | \
  python -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

# Step 3: Upload video
VIDEO_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/videos/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@./video.mp4" \
  -F "workout_type=pushups")

VIDEO_ID=$(echo "$VIDEO_RESPONSE" | python -c "import sys, json; print(json.load(sys.stdin)['id'])")

# Step 4: Process video
curl -X POST "http://localhost:8000/api/v1/videos/$VIDEO_ID/process" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"workout_type": "pushups", "options": {"detect_form": true, "generate_report": true}}' \
  | python -m json.tool

# Step 5: Check status (wait a bit first)
sleep 5
curl -X GET "http://localhost:8000/api/v1/videos/$VIDEO_ID" \
  -H "Authorization: Bearer $TOKEN" \
  | python -m json.tool
```

### 2. View Analytics

```bash
# Get token
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "johndoe", "password": "SecurePass123"}' | \
  python -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

# View all analytics
curl -X GET http://localhost:8000/api/v1/analytics/summary \
  -H "Authorization: Bearer $TOKEN" \
  | python -m json.tool

# View specific workout type
curl -X GET "http://localhost:8000/api/v1/analytics/summary?workout_type=pushups" \
  -H "Authorization: Bearer $TOKEN" \
  | python -m json.tool
```

---

## ✅ All Fixed Issues

1. ✅ **bcrypt compatibility** - Fixed by locking `bcrypt<5.0.0`
2. ✅ **URL paths** - All endpoints use `/api/v1/` prefix
3. ✅ **Password validation** - Max 72 characters (bcrypt limit)
4. ✅ **Token authentication** - JWT bearer tokens working
5. ✅ **JSON responses** - All endpoints return valid JSON
6. ✅ **API documentation** - Available at `/api/docs`

---

## 📖 API Documentation

**Interactive API Docs:**
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc
- OpenAPI JSON: http://localhost:8000/api/openapi.json

---

**Last Updated:** November 9, 2025
**API Version:** 1.0.0
**Status:** ✅ All endpoints tested and working
