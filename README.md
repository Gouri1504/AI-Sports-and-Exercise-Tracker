# 🏋️ AI Sports & Exercise Tracker

**Your personal AI coach that watches your workouts and gives you real-time feedback!**

Think of this as having a personal trainer in your pocket. Upload a video of your push-ups, and the AI will tell you exactly what you're doing right and wrong - like having eyes on your form 24/7.

---

## 🎯 What Does This Do?

Imagine you're doing push-ups at home. You record a video on your phone. You upload it here. Within seconds, you get:

- ✅ How many push-ups you did correctly
- ❌ How many were incorrect (and why)
- 📊 Your form accuracy percentage
- 💡 Specific tips to improve (like "keep your back straight" or "go deeper")
- 📈 Progress tracking over time

**Plus:** You can use your webcam for real-time analysis, or even stream live workouts!

---

## 🚀 Quick Start (In 3 Steps!)

### Step 1: Install Everything
```bash
pip install -r requirements.txt
```

This installs all the smart AI stuff that can watch and analyze your workouts.

### Step 2: Start the System
```bash
./start_api.sh
```

This starts:
- The main app (your workout analyzer)
- Background workers (to process videos)
- A monitoring dashboard (to see what's happening)

### Step 3: Open Your Browser
Go to: **http://localhost:8000/api/docs**

You'll see a beautiful interface where you can upload videos and get results!

---

## 📱 How to Use It

### Method 1: Web Interface (Easiest!)

1. **Start the app**: `./start_api.sh`
2. **Open**: http://localhost:8000/api/docs
3. **Register**: Create an account (takes 10 seconds)
4. **Upload**: Drop your workout video
5. **Wait**: The AI analyzes it (usually 30 seconds)
6. **See Results**: Get detailed feedback!

### Method 2: Using Your Phone App

Use the cURL commands or any API client (Postman, Insomnia) to connect from your phone app.

### Method 3: Live Webcam

Run the Streamlit apps:
```bash
# For push-ups
streamlit run src/ui/streamlit_app.py

# For badminton
streamlit run src/ui/badminton_app.py

# For live streaming
streamlit run src/ui/webrtc_app.py
```

---

## 🎓 Understanding the System

### What's Happening Behind the Scenes?

1. **You upload a video** → System saves it
2. **System analyzes each frame** → AI looks at your body position
3. **Counts your reps** → Knows when you go down and up
4. **Checks your form** → Measures angles, alignment, depth
5. **Gives feedback** → Tells you exactly what to improve
6. **Saves everything** → Track your progress over time

### The Smart Parts

- **TensorFlow/MoveNet**: The AI "brain" that can see your body position
- **FastAPI**: The main system that handles requests
- **Celery**: Background worker that processes videos without blocking
- **SQLite/PostgreSQL**: Database that remembers all your workouts
- **WebSocket**: Allows real-time communication for live workouts

---

## 📹 Features Explained Simply

### 1. Push-up Analysis
**What it does**: Counts your push-ups and checks your form.

**What it checks**:
- Are you going deep enough? (90° elbow angle)
- Is your back straight?
- Are your feet close together?
- Are you moving at a good tempo?

**What you get**:
- Correct count: 12 ✅
- Incorrect count: 3 ❌ (with reasons why)
- Form accuracy: 80%
- Rep-by-rep breakdown with timestamps

### 2. Video Upload & Processing
**What it does**: You upload, we analyze.

**File support**:
- MP4, AVI, MOV
- Up to 100MB
- Any resolution (but 720p or higher is better)

**Processing time**:
- ~30 seconds for a 1-minute video
- Depends on video length and quality

### 3. Real-time Webcam Tracking
**What it does**: Live feedback while you work out!

**How it works**:
- Turn on your webcam
- Start your workout
- See rep counter and feedback in real-time
- Like having a trainer watching you

### 4. AI Coaching (Gemini Integration)
**What it does**: Gets super detailed analysis from Google's AI.

**What it tells you**:
- Detailed form breakdown
- Personalized improvement plan
- Exercises to fix weak points
- Timeline for progress

**How to use**:
1. Get API key from Google AI Studio (free!)
2. Run: `streamlit run src/ui/gemini_app.py`
3. Upload your workout JSON + video
4. Get coaching advice

### 5. Live Streaming
**What it does**: Stream your workout and get analyzed live.

**Perfect for**:
- Virtual training sessions
- Remote coaching
- Live workout classes
- Real-time competitions

### 6. Analytics Dashboard
**What it does**: Shows your progress over time.

**You can see**:
- Total workouts this week/month
- Average form accuracy trend
- Most improved areas
- Personal records
- Charts and graphs

---

## 🎮 All the Apps

This project has multiple apps for different use cases:

### 1. FastAPI Backend (Main API)
```bash
./start_api.sh
# Visit: http://localhost:8000/api/docs
```
**For**: Uploading videos, getting results, tracking progress

### 2. Push-ups Tracker
```bash
streamlit run src/ui/streamlit_app.py
```
**For**: Webcam or video upload push-up tracking

### 3. Badminton Tracker
```bash
streamlit run src/ui/badminton_app.py
```
**For**: Badminton shot detection and serve practice

### 4. WebRTC Live Stream
```bash
streamlit run src/ui/webrtc_app.py
```
**For**: Ultra-low latency live workout tracking

### 5. Gemini AI Coach
```bash
streamlit run src/ui/gemini_app.py
```
**For**: AI-powered detailed analysis and coaching

---

## 📊 What You Get (Example Output)

After uploading a push-up video, you get a JSON report like this:

```json
{
  "workout_type": "pushup",
  "summary": {
    "total_reps": 15,
    "correct_reps": 12,
    "incorrect_reps": 3,
    "form_accuracy": 80.0,
    "duration_seconds": 45.2
  },
  "reps": [
    {
      "rep_number": 1,
      "status": "correct",
      "duration": 1.3,
      "angles": {
        "min": 85,
        "max": 165,
        "average": 125
      },
      "feedback": []
    },
    {
      "rep_number": 2,
      "status": "incorrect",
      "duration": 0.9,
      "angles": {
        "min": 100,
        "max": 160
      },
      "feedback": [
        "Insufficient depth - go lower",
        "Back not straight - engage your core"
      ]
    }
  ],
  "recommendations": [
    "Great job! 80% accuracy",
    "Focus on depth - aim for 90° elbow angle",
    "Keep practicing!"
  ]
}
```

**In human terms:**
- You did 15 push-ups total
- 12 were good, 3 had form issues
- Rep #2: You didn't go deep enough and your back wasn't straight
- Overall: 80% form accuracy (pretty good!)

---

## 🧪 Testing the API

### Quick Test
```bash
# Make sure API is running
curl http://localhost:8000/health
```

### Complete Test
```bash
# Run automated tests
./TEST_API.sh
```

### Manual Testing
See `CURL_COMMANDS.md` for complete examples of:
- Registering a user
- Uploading a video
- Processing it
- Getting results
- Live streaming

---

## 🛠️ How It Works (Technical Overview)

### Architecture

```
┌─────────────────┐
│   Your Device   │ (Phone, Webcam, Video File)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   FastAPI App   │ (Receives videos, returns results)
└────────┬────────┘
         │
         ├─────────────────┐
         │                 │
         ▼                 ▼
┌─────────────┐   ┌──────────────┐
│  Database   │   │ Celery Worker│ (Processes videos in background)
│  (SQLite)   │   │  (+ Redis)   │
└─────────────┘   └──────┬───────┘
                         │
                         ▼
                  ┌─────────────┐
                  │  TensorFlow │ (AI model that sees your body)
                  │   MoveNet   │
                  └─────────────┘
```

### What Each Part Does

1. **FastAPI**: The "front door" - handles all requests
2. **Celery**: The "worker" - processes videos in background
3. **Redis**: The "messenger" - tells workers what to do
4. **SQLite**: The "memory" - remembers all your workouts
5. **TensorFlow**: The "brain" - analyzes your form
6. **WebSocket**: The "live connection" - for real-time updates

---

## 📁 Project Structure (Simplified)

```
sports-and-exercise-ai-tracking/
│
├── src/
│   ├── api/              # Main API (FastAPI)
│   │   ├── routers/      # Different endpoints (auth, videos, etc.)
│   │   ├── models/       # Database tables
│   │   └── tasks/        # Background jobs
│   │
│   ├── detectors/        # AI workout analyzers
│   │   ├── pushup_detector.py
│   │   └── badminton_detector.py
│   │
│   ├── ui/               # Web interfaces
│   │   ├── streamlit_app.py
│   │   └── webrtc_app.py
│   │
│   └── utils/            # Helper functions
│
├── data/                 # Where videos and database live
├── logs/                 # Error logs and debugging
│
├── start_api.sh          # Start everything (one command!)
├── TEST_API.sh           # Test everything
└── README.md             # This file!
```

---

## 🎯 Supported Workouts

### ✅ Currently Working

#### 1. Push-ups
**What it tracks**:
- Rep count (correct/incorrect)
- Elbow angle (should be ~90° at bottom)
- Body alignment (straight back)
- Feet position
- Movement tempo

**Works with**:
- Standard push-ups
- Wide push-ups
- Diamond push-ups
- (Any variation where form is similar)

#### 2. Badminton
**What it tracks**:
- Shot types (smash, clear, drop)
- Serve form
- Racket position
- Body rotation
- Footwork

**Modes**:
- Learn Serve: Practice your serve
- Real-time Play: Analyze your game

### 🔜 Coming Soon
- Squats
- Planks
- Pull-ups
- Sit-ups
- Lunges
- Yoga poses

---

## ⚙️ Configuration

### Basic Settings

Everything is in `.env` file:

```env
# API Settings
SECRET_KEY=your-secret-here
PORT=8000

# Database
DATABASE_URL=sqlite+aiosqlite:///./data/workouts.db

# File Upload
MAX_UPLOAD_SIZE=104857600  # 100MB
ALLOWED_ORIGINS=["http://localhost:3000"]

# Gemini AI (optional)
GOOGLE_AI_API_KEY=your-key-here
```

### Adjusting Detection

Edit `src/config/settings.py`:

```python
# Make push-up detection stricter or more lenient
PUSHUP_THRESHOLDS = {
    "down_angle": 90,        # Lower = stricter (must go deeper)
    "up_angle": 160,         # Higher = stricter (must extend more)
    "angle_tolerance": 10,   # Lower = less forgiving
}
```

---

## 🐛 Troubleshooting

### Problem: "Connection refused" or "Can't connect to API"
**Solution**: Make sure API is running
```bash
./start_api.sh
```

### Problem: "Video processing failed"
**Solutions**:
1. Check video format (MP4, AVI, MOV only)
2. Check file size (max 100MB)
3. Make sure Celery worker is running
4. Check logs: `tail -f logs/api.log`

### Problem: "No reps detected"
**Solutions**:
1. Make sure full body is visible in video
2. Check lighting (should be well-lit)
3. Make sure you're doing the exercise (sounds obvious!)
4. Try adjusting thresholds in config

### Problem: "Token expired"
**Solution**: Login again to get a new token

### Problem: "Import errors" or "Module not found"
**Solution**: Reinstall dependencies
```bash
pip install -r requirements.txt
```

### Problem: Redis not working
**Solution**:
```bash
# macOS
brew services start redis

# Linux
sudo service redis start

# Or with Docker
docker run -d -p 6379:6379 redis:alpine
```

---

## 💡 Tips & Best Practices

### For Best Results

**Video Quality**:
- ✅ 720p or higher resolution
- ✅ Well-lit room
- ✅ Solid background (not too busy)
- ✅ Full body visible
- ✅ Camera stable (not shaky)

**Camera Position**:
- ✅ Side view for push-ups (can see elbow angle)
- ✅ 5-10 feet away
- ✅ Waist height
- ✅ Perpendicular to your body

**Clothing**:
- ✅ Fitted clothing (easier for AI to see body)
- ✅ Contrasting colors (not same as background)

### For Developers

**Adding New Exercises**:
1. Create detector in `src/detectors/`
2. Inherit from `BaseDetector`
3. Implement `process_frame()` method
4. Add to UI apps

**Modifying AI Model**:
- Current: MoveNet Lightning (fast, accurate)
- Can switch to MoveNet Thunder (slower, more accurate)
- Or use your own pose detection model

---

## 📚 Learn More

### Documentation Files
- `CURL_COMMANDS.md` - How to test the API
- `src/api/README.md` - API technical details
- `TEST_API.sh` - Automated testing script

### External Resources
- [MoveNet Documentation](https://www.tensorflow.org/hub/tutorials/movenet)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Streamlit Docs](https://docs.streamlit.io/)

---

## 🎓 How Does the AI Actually Work?

### Simple Explanation

1. **Pose Detection**: The AI (MoveNet) can identify 17 key points on your body:
   - Head, neck, shoulders
   - Elbows, wrists
   - Hips, knees, ankles

2. **Angle Calculation**: We calculate angles between these points:
   - Elbow angle = angle between shoulder-elbow-wrist
   - Back angle = angle from shoulders to hips

3. **State Machine**: We track where you are in the exercise:
   - UP position (arms extended)
   - DOWN position (lowest point)
   - TRANSITION (moving between)

4. **Rep Counting**: When you go UP → DOWN → UP, that's one rep!

5. **Form Analysis**: We check:
   - Is elbow angle ~90° when DOWN? (Good depth)
   - Is back straight? (Body alignment)
   - Are feet together? (Proper form)

6. **Feedback**: If something's wrong, we tell you specifically what to fix.

### Not So Simple (For Nerds 🤓)

- Uses TensorFlow's MoveNet single-pose model
- 17 keypoint detection at 30+ FPS
- Real-time inference on CPU
- Kalman filtering for smooth tracking
- Multi-frame analysis for rep validation
- Configurable confidence thresholds
- JSON serialization for all data
- Async processing with Celery
- WebSocket for real-time updates

---

## 🚀 Advanced Usage

### Running in Production

1. **Use PostgreSQL** instead of SQLite:
```python
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/workout_db
```

2. **Enable Redis auth**:
```python
REDIS_URL=redis://:password@localhost:6379/0
```

3. **Set strong secrets**:
```bash
SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
```

4. **Use Docker**:
```bash
docker-compose up -d
```

### Scaling

- **More workers**: Start multiple Celery workers
- **Load balancer**: Use nginx for multiple API instances
- **Cloud storage**: Upload videos to S3/GCS
- **CDN**: Serve static files from CDN

---

## 🤝 Contributing

Want to add a new exercise? Here's how:

1. Create detector in `src/detectors/`
2. Add UI in `src/ui/`
3. Update tests
4. Submit pull request

**Ideas for contributions**:
- Add new exercises (squats, planks, etc.)
- Improve AI accuracy
- Add mobile app
- Create workout plans
- Social features (leaderboards)

---

## 📄 License

For educational and personal use.

---

## 🙏 Credits

**Built with**:
- TensorFlow & MoveNet (Google)
- FastAPI (Tiangolo)
- Streamlit (Snowflake)
- Celery (Celery Project)
- OpenCV (Intel)

**Special thanks to**:
- Google Research for MoveNet
- Open source community

---

## 📞 Support

**Having issues?**
1. Check `logs/api.log` for errors
2. Read the troubleshooting section above
3. Run `./TEST_API.sh` to diagnose
4. Check if all services are running

**Feature requests?**
Open an issue with your idea!

---

## 🎉 Quick Start Commands Cheat Sheet

```bash
# Install
pip install -r requirements.txt

# Start everything
./start_api.sh

# Test
./TEST_API.sh
curl http://localhost:8000/health

# Use different apps
streamlit run src/ui/streamlit_app.py        # Push-ups
streamlit run src/ui/webrtc_app.py           # Live stream
streamlit run src/ui/gemini_app.py           # AI coach
streamlit run src/ui/badminton_app.py        # Badminton

# Stop
Ctrl+C (in terminal)

# View logs
tail -f logs/api.log

# Monitor Celery
open http://localhost:5555
```

---

**Version**: 3.0.0  
**Status**: Production Ready ✅  
**Last Updated**: November 2025

**Ready to transform your workouts! 💪🚀**

---

*Made with ❤️ and lots of push-ups*
