# 📝 API Testing with cURL Commands

This guide shows you how to test every API endpoint using simple cURL commands.

---

## 🚀 Quick Start

**Make sure your API is running:**
```bash
./start_api.sh
```

---

## 1️⃣ Health Check

**Test if API is running:**
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": 1699123456.789,
  "version": "1.0.0"
}
```

---

## 2️⃣ Register a New User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "username": "john",
    "password": "SecurePass123!",
    "full_name": "John Doe",
    "fitness_level": "beginner",
    "goals": "Build strength and improve form"
  }'
```

**Response:** You'll get an `access_token` - save it!

---

## 3️⃣ Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john",
    "password": "SecurePass123!"
  }'
```

**Save your token from the response:**
```bash
export TOKEN="your_access_token_here"
```

---

## 4️⃣ Get Your Profile

```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 5️⃣ Upload a Push-up Video

```bash
curl -X POST "http://localhost:8000/api/v1/videos/upload" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@pushups.mp4" \
  -F "workout_type=pushup"
```

**Response will include a `video_id` - save it!**

---

## 6️⃣ Process the Video (Analyze Push-ups)

```bash
# Replace VIDEO_ID with the ID from upload response
export VIDEO_ID=1

curl -X POST "http://localhost:8000/api/v1/videos/$VIDEO_ID/process" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"video_id\": $VIDEO_ID,
    \"workout_type\": \"pushup\"
  }"
```

**Response includes `task_id` for tracking progress**

---

## 7️⃣ Check Video Processing Status

```bash
curl -X GET "http://localhost:8000/api/v1/videos/$VIDEO_ID/status" \
  -H "Authorization: Bearer $TOKEN"
```

**Status values:**
- `uploaded` - Just uploaded
- `queued` - Waiting to process
- `processing` - Currently analyzing
- `completed` - Done! ✅
- `failed` - Something went wrong ❌

---

## 8️⃣ Get List of Your Videos

```bash
curl -X GET "http://localhost:8000/api/v1/videos/" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 9️⃣ Get Specific Video Details

```bash
curl -X GET "http://localhost:8000/api/v1/videos/$VIDEO_ID" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 🔟 Create a Workout Session

```bash
curl -X POST "http://localhost:8000/api/v1/workouts/sessions" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "workout_id": 1,
    "video_id": 1,
    "session_type": "video"
  }'
```

---

## 1️⃣1️⃣ Get Your Workout Sessions

```bash
curl -X GET "http://localhost:8000/api/v1/workouts/sessions" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 1️⃣2️⃣ Get Session Details (with Rep-by-Rep Data)

```bash
# Replace SESSION_ID with your session ID
export SESSION_ID=1

curl -X GET "http://localhost:8000/api/v1/workouts/sessions/$SESSION_ID" \
  -H "Authorization: Bearer $TOKEN"
```

**This gives you:**
- Total reps (correct/incorrect)
- Form accuracy percentage
- Rep-by-rep breakdown
- Angle measurements
- Feedback for each rep

---

## 1️⃣3️⃣ Get Your Analytics

**Last 30 days:**
```bash
curl -X GET "http://localhost:8000/api/v1/analytics/?days=30" \
  -H "Authorization: Bearer $TOKEN"
```

**Quick summary:**
```bash
curl -X GET "http://localhost:8000/api/v1/analytics/summary" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 1️⃣4️⃣ WebSocket Live Streaming

### Check WebSocket Status:
```bash
curl -X GET "http://localhost:8000/api/v1/stream/status"
```

### Connect via JavaScript:
```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/stream/ws/myclient123');

ws.onopen = () => {
  console.log('Connected!');
  
  // Start workout session
  ws.send(JSON.stringify({
    type: 'start',
    workout_type: 'pushup'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
  
  if (data.type === 'rep_update') {
    console.log(`Reps completed: ${data.reps}`);
  }
};

// Send when you detect a rep
ws.send(JSON.stringify({
  type: 'rep_detected',
  status: 'correct'
}));

// Stop session
ws.send(JSON.stringify({
  type: 'stop'
}));
```

### Test WebSocket with Python:
```python
import websockets
import json
import asyncio

async def test_live_stream():
    uri = "ws://localhost:8000/api/v1/stream/ws/testclient"
    
    async with websockets.connect(uri) as ws:
        # Start session
        await ws.send(json.dumps({
            "type": "start",
            "workout_type": "pushup"
        }))
        
        # Listen for messages
        message = await ws.recv()
        print(f"Received: {message}")

asyncio.run(test_live_stream())
```

---

## 🧪 Complete Test Script

**Run all tests automatically:**
```bash
./TEST_API.sh
```

This script will:
1. ✅ Check API health
2. ✅ Register/login a test user
3. ✅ Upload a video (if pushups.mp4 exists)
4. ✅ Process the video
5. ✅ Get analytics
6. ✅ Test WebSocket

---

## 💡 Pro Tips

### Save Your Token
```bash
# After login, save token
export TOKEN="eyJ0eXAiOiJKV1QiLCJhbGc..."

# Now use $TOKEN in all commands
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/auth/me
```

### Pretty Print JSON
```bash
curl http://localhost:8000/health | python -m json.tool
```

### Save Response to File
```bash
curl -X POST "..." > response.json
```

### See Full Request/Response
```bash
curl -v http://localhost:8000/health
```

---

## 🎯 Complete Example: Push-up Analysis

Here's a complete workflow from start to finish:

```bash
# 1. Register
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","username":"user","password":"pass123"}' \
  > register_response.json

# 2. Extract token
TOKEN=$(cat register_response.json | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)
echo "Token: $TOKEN"

# 3. Upload video
curl -X POST "http://localhost:8000/api/v1/videos/upload" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@pushups.mp4" \
  -F "workout_type=pushup" \
  > upload_response.json

# 4. Extract video ID
VIDEO_ID=$(cat upload_response.json | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)
echo "Video ID: $VIDEO_ID"

# 5. Process video
curl -X POST "http://localhost:8000/api/v1/videos/$VIDEO_ID/process" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"video_id\":$VIDEO_ID,\"workout_type\":\"pushup\"}" \
  > process_response.json

# 6. Wait a bit for processing
sleep 10

# 7. Check status
curl -X GET "http://localhost:8000/api/v1/videos/$VIDEO_ID/status" \
  -H "Authorization: Bearer $TOKEN"

# 8. Get sessions
curl -X GET "http://localhost:8000/api/v1/workouts/sessions" \
  -H "Authorization: Bearer $TOKEN" \
  > sessions.json

# 9. Get analytics
curl -X GET "http://localhost:8000/api/v1/analytics/" \
  -H "Authorization: Bearer $TOKEN" \
  > analytics.json

echo "✅ Complete! Check the JSON files for results."
```

---

## 🐛 Troubleshooting

### Connection Refused
- **Problem**: `Failed to connect to localhost port 8000`
- **Solution**: Start the API with `./start_api.sh`

### Unauthorized (401)
- **Problem**: `{"detail":"Could not validate credentials"}`
- **Solution**: Your token expired or is invalid. Login again.

### Video Upload Failed
- **Problem**: File too large or wrong format
- **Solution**: 
  - Max size: 100MB
  - Formats: MP4, AVI, MOV

### Processing Stuck
- **Problem**: Video status stays "queued"
- **Solution**: Check if Celery worker is running:
  ```bash
  celery -A src.api.tasks.celery_app inspect active
  ```

---

**Happy Testing! 🚀**

