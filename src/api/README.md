# FastAPI Backend Documentation

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start Redis (for Celery)
```bash
# macOS
brew services start redis

# Linux
sudo service redis start

# Or using Docker
docker run -d -p 6379:6379 redis:alpine
```

### 3. Start API Server
```bash
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Start Celery Worker
```bash
celery -A src.api.tasks.celery_app worker --loglevel=info
```

### 5. Start Celery Flower (optional, for monitoring)
```bash
celery -A src.api.tasks.celery_app flower
```

## 📚 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **OpenAPI JSON**: http://localhost:8000/api/openapi.json

## 🔐 Authentication

### Register a new user
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "testuser",
    "password": "securepassword123",
    "fitness_level": "beginner"
  }'
```

### Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "securepassword123"
  }'
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "testuser",
    ...
  }
}
```

### Use the token
```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## 📹 Video Upload & Processing

### 1. Upload Video
```bash
curl -X POST "http://localhost:8000/api/v1/videos/upload" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@pushups.mp4" \
  -F "workout_type=pushup"
```

Response:
```json
{
  "id": 1,
  "filename": "abc123.mp4",
  "file_size": 10485760,
  "processing_status": "uploaded",
  ...
}
```

### 2. Process Video
```bash
curl -X POST "http://localhost:8000/api/v1/videos/1/process" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "video_id": 1,
    "workout_type": "pushup"
  }'
```

Response:
```json
{
  "message": "Video queued for processing",
  "task_id": "abc-def-123",
  "video_id": 1,
  "status_url": "/api/v1/videos/1/status"
}
```

### 3. Check Processing Status
```bash
curl -X GET "http://localhost:8000/api/v1/videos/1/status" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 📊 Workout Sessions

### Get All Sessions
```bash
curl -X GET "http://localhost:8000/api/v1/workouts/sessions" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Get Session Details
```bash
curl -X GET "http://localhost:8000/api/v1/workouts/sessions/1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 📈 Analytics

### Get User Analytics
```bash
curl -X GET "http://localhost:8000/api/v1/analytics/?days=30" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Response:
```json
{
  "user_id": 1,
  "total_sessions": 15,
  "total_reps": 250,
  "correct_reps": 200,
  "incorrect_reps": 50,
  "average_accuracy": 80.0,
  "favorite_workout": "Push-ups",
  "recent_sessions": [...],
  "progress_chart": {...}
}
```

## 🔴 WebSocket Live Streaming

### Connect to WebSocket
```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/stream/ws/client_123');

ws.onopen = () => {
  console.log('Connected');
  
  // Start workout session
  ws.send(JSON.stringify({
    type: 'start',
    workout_type: 'pushup'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Message:', data);
  
  if (data.type === 'rep_update') {
    console.log(`Reps: ${data.reps}`);
  }
};

// Send frame data
ws.send(JSON.stringify({
  type: 'frame',
  data: { frame_number: 123, ... }
}));

// Rep detected
ws.send(JSON.stringify({
  type: 'rep_detected',
  status: 'correct'
}));

// Stop session
ws.send(JSON.stringify({
  type: 'stop'
}));
```

## 📦 API Endpoints

### Authentication (`/api/v1/auth`)
- `POST /register` - Register new user
- `POST /login` - Login user
- `GET /me` - Get current user profile
- `PUT /me` - Update user profile

### Videos (`/api/v1/videos`)
- `POST /upload` - Upload video
- `GET /` - Get all user videos
- `GET /{video_id}` - Get video details
- `POST /{video_id}/process` - Process video
- `GET /{video_id}/status` - Get processing status
- `DELETE /{video_id}` - Delete video

### Workouts (`/api/v1/workouts`)
- `GET /types` - Get workout types
- `POST /sessions` - Create session
- `GET /sessions` - Get all sessions
- `GET /sessions/{id}` - Get session details
- `PATCH /sessions/{id}` - Update session
- `DELETE /sessions/{id}` - Delete session

### Analytics (`/api/v1/analytics`)
- `GET /` - Get user analytics
- `GET /summary` - Get analytics summary

### Live Stream (`/api/v1/stream`)
- `WS /ws/{client_id}` - WebSocket connection
- `GET /status` - Get streaming status
- `POST /broadcast` - Broadcast message

## 🛠️ Configuration

Edit `.env` file:
```env
# API Configuration
SECRET_KEY=your-secret-key-here
ENVIRONMENT=development
DEBUG=true

# Database
DATABASE_URL=sqlite+aiosqlite:///./data/workouts.db

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# File Upload
UPLOAD_DIR=./data/uploads
MAX_UPLOAD_SIZE=104857600

# Gemini AI (optional)
GOOGLE_AI_API_KEY=your-gemini-api-key
```

## 🧪 Testing

### Run Tests
```bash
pytest src/api/tests/
```

### Test with curl
```bash
# Health check
curl http://localhost:8000/health

# API status
curl http://localhost:8000/api/v1/status
```

## 📝 Database Migrations

### Create Migration
```bash
alembic revision --autogenerate -m "description"
```

### Run Migrations
```bash
alembic upgrade head
```

### Rollback
```bash
alembic downgrade -1
```

## 🚀 Production Deployment

### Using Docker
```bash
docker-compose up -d
```

### Using systemd
Create `/etc/systemd/system/workout-api.service`:
```ini
[Unit]
Description=Workout Tracker API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/app
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/uvicorn src.api.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

## 📊 Monitoring

### Celery Flower
Visit: http://localhost:5555

### API Logs
```bash
tail -f logs/api.log
```

### Health Check
```bash
curl http://localhost:8000/health
```

## 🔒 Security

- JWT token authentication
- Password hashing with bcrypt
- Rate limiting (100 requests/minute)
- CORS protection
- File upload validation
- SQL injection prevention (SQLAlchemy)

## 🎯 Performance

- Async/await for I/O operations
- Connection pooling
- Task queue for long-running operations
- GZip compression
- Redis caching (optional)

## 🐛 Troubleshooting

### Redis not running
```bash
# Check status
redis-cli ping

# Start Redis
redis-server
```

### Database issues
```bash
# Reset database
rm data/workouts.db
# Restart API to recreate
```

### Celery not processing
```bash
# Check worker status
celery -A src.api.tasks.celery_app status

# Restart worker
celery -A src.api.tasks.celery_app worker --loglevel=info
```

---

**Need help?** Check the main [README.md](../../README.md) or open an issue.

