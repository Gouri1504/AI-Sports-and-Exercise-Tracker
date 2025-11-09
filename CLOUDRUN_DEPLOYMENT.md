# 🚀 Google Cloud Run Deployment Guide

Complete guide to deploying the AI Sports Tracker API to Google Cloud Run with optional GPU support.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start (CPU)](#quick-start-cpu)
3. [GPU Deployment](#gpu-deployment)
4. [Manual Deployment](#manual-deployment)
5. [Configuration](#configuration)
6. [Monitoring](#monitoring)
7. [Cost Optimization](#cost-optimization)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### 1. Google Cloud Account
- Active GCP project
- Billing enabled
- Cloud Run API enabled
- Container Registry API enabled
- Cloud Build API enabled

### 2. Local Setup
```bash
# Install Google Cloud SDK
brew install google-cloud-sdk  # macOS
# OR download from: https://cloud.google.com/sdk/docs/install

# Authenticate
gcloud auth login

# Set project
gcloud config set project YOUR_PROJECT_ID

# Configure Docker for GCR
gcloud auth configure-docker
```

### 3. Enable Required APIs
```bash
# Enable necessary APIs
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  containerregistry.googleapis.com \
  compute.googleapis.com
```

---

## Quick Start (CPU)

### Option A: Automated Deployment (Recommended)

```bash
# 1. Clone or navigate to project
cd "/path/to/sports and excercise ai tracking"

# 2. Set environment variables
export PROJECT_ID="your-gcp-project-id"
export REGION="us-central1"

# 3. Deploy using Cloud Build
gcloud builds submit --config=cloudbuild.yaml

# That's it! Your API is now deployed.
```

### Option B: Manual Docker Build & Deploy

```bash
# 1. Build Docker image locally
docker build -t gcr.io/$PROJECT_ID/sports-tracker-api:latest -f Dockerfile.cloudrun .

# 2. Push to Google Container Registry
docker push gcr.io/$PROJECT_ID/sports-tracker-api:latest

# 3. Deploy to Cloud Run
gcloud run deploy sports-tracker-api \
  --image=gcr.io/$PROJECT_ID/sports-tracker-api:latest \
  --region=us-central1 \
  --platform=managed \
  --allow-unauthenticated \
  --memory=4Gi \
  --cpu=2 \
  --timeout=3600 \
  --max-instances=10
```

**Your API will be available at:** `https://sports-tracker-api-XXXX-uc.a.run.app`

---

## GPU Deployment

### Why Use GPU?
- **10-50x faster** video processing
- Better for high-resolution videos
- More concurrent processing capability

### GPU Options on Cloud Run
| GPU Type | Performance | Cost | Best For |
|----------|------------|------|----------|
| **nvidia-l4** | Excellent | $$$ | Production (recommended) |
| nvidia-tesla-t4 | Good | $$ | Development/Testing |
| nvidia-tesla-a100 | Maximum | $$$$ | Heavy workloads |

### Deploy with GPU

```bash
# 1. Set project and region (GPU available regions)
export PROJECT_ID="your-gcp-project-id"
export REGION="us-central1"  # GPU regions: us-central1, us-west1, europe-west4

# 2. Deploy using GPU build config
gcloud builds submit --config=cloudbuild.gpu.yaml

# OR manual deployment:
gcloud run deploy sports-tracker-api-gpu \
  --image=gcr.io/$PROJECT_ID/sports-tracker-api-gpu:latest \
  --region=$REGION \
  --platform=managed \
  --allow-unauthenticated \
  --memory=8Gi \
  --cpu=4 \
  --gpu=1 \
  --gpu-type=nvidia-l4 \
  --timeout=3600 \
  --concurrency=1 \
  --max-instances=5 \
  --min-instances=0
```

**Important GPU Notes:**
- GPU instances are **expensive** (~$0.50-2.00/hour)
- Set `min-instances=0` to scale to zero when idle
- Use `concurrency=1` for GPU (TensorFlow doesn't share GPU well)
- Longer cold start times (30-60 seconds)

---

## Manual Deployment

### Step 1: Prepare Environment Variables

Create `.env.production`:
```bash
# API Configuration
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=your-super-secret-key-change-this

# Database (use Cloud SQL or Firestore for production)
DATABASE_URL=sqlite+aiosqlite:///./data/workouts.db

# Optional: External Database
# DATABASE_URL=postgresql+asyncpg://user:pass@/dbname?host=/cloudsql/project:region:instance

# CORS (add your frontend domain)
ALLOWED_ORIGINS=https://your-frontend-domain.com,https://sports-tracker-api-XXXX.run.app

# GPU Configuration (if using GPU)
USE_GPU=true
CUDA_VISIBLE_DEVICES=0
TF_FORCE_GPU_ALLOW_GROWTH=true
```

### Step 2: Build and Test Locally

```bash
# Build
docker build -t sports-tracker-api -f Dockerfile.cloudrun .

# Test locally
docker run -p 8080:8080 \
  -e PORT=8080 \
  -v $(pwd)/data:/app/data \
  sports-tracker-api

# Test endpoint
curl http://localhost:8080/health
```

### Step 3: Deploy to Cloud Run

```bash
# Tag for GCR
docker tag sports-tracker-api gcr.io/$PROJECT_ID/sports-tracker-api:v1

# Push
docker push gcr.io/$PROJECT_ID/sports-tracker-api:v1

# Deploy
gcloud run deploy sports-tracker-api \
  --image=gcr.io/$PROJECT_ID/sports-tracker-api:v1 \
  --region=us-central1 \
  --platform=managed \
  --allow-unauthenticated \
  --memory=4Gi \
  --cpu=2 \
  --timeout=3600 \
  --set-env-vars="ENVIRONMENT=production,DEBUG=false" \
  --set-secrets="SECRET_KEY=sports-tracker-secret-key:latest"
```

---

## Configuration

### Environment Variables

Set via Cloud Run console or CLI:

```bash
gcloud run services update sports-tracker-api \
  --region=us-central1 \
  --set-env-vars="
    ENVIRONMENT=production,
    DEBUG=false,
    MAX_UPLOAD_SIZE=104857600,
    TASK_TIMEOUT=3600
  "
```

### Secrets Management

```bash
# Create secret
echo -n "your-secret-key" | gcloud secrets create sports-tracker-secret-key --data-file=-

# Grant access to Cloud Run
gcloud secrets add-iam-policy-binding sports-tracker-secret-key \
  --member=serviceAccount:PROJECT_NUMBER-compute@developer.gserviceaccount.com \
  --role=roles/secretmanager.secretAccessor

# Update service to use secret
gcloud run services update sports-tracker-api \
  --region=us-central1 \
  --set-secrets="SECRET_KEY=sports-tracker-secret-key:latest"
```

### Custom Domain

```bash
# Map custom domain
gcloud run domain-mappings create \
  --service=sports-tracker-api \
  --domain=api.yourdomain.com \
  --region=us-central1

# Follow DNS instructions provided by the command
```

---

## Monitoring

### Cloud Run Dashboard
```
https://console.cloud.google.com/run
```

### View Logs
```bash
# Real-time logs
gcloud run services logs tail sports-tracker-api --region=us-central1

# Filter by severity
gcloud run services logs read sports-tracker-api \
  --region=us-central1 \
  --severity=ERROR \
  --limit=50
```

### Metrics
- **Request count**: Monitor traffic
- **Request latency**: Performance tracking
- **Container instances**: Scaling behavior
- **Billable time**: Cost monitoring

### Set Up Alerts

```bash
# Create alert for high error rate
gcloud alpha monitoring policies create \
  --notification-channels=CHANNEL_ID \
  --display-name="High Error Rate Alert" \
  --condition-display-name="Error rate > 5%" \
  --condition-threshold-value=5 \
  --condition-threshold-duration=300s
```

---

## Cost Optimization

### 1. CPU Deployment Costs

**Typical costs (us-central1):**
- Memory: $0.0000025/GB-second
- CPU: $0.000024/vCPU-second
- Requests: $0.40/million

**Example (4GB RAM, 2 vCPU, 1000 requests/day):**
- ~$20-50/month

### 2. GPU Deployment Costs

**NVIDIA L4 GPU:**
- GPU: ~$0.60/hour
- Memory + CPU: ~$0.30/hour
- **Total: ~$0.90/hour** when running

**Cost Optimization Tips:**
```bash
# Set minimum instances to 0 (scale to zero)
--min-instances=0

# Set maximum instances limit
--max-instances=5

# Use CPU for light workloads, GPU for heavy processing
```

### 3. Free Tier

Cloud Run free tier per month:
- 2 million requests
- 360,000 GB-seconds
- 180,000 vCPU-seconds

### 4. Cost Monitoring

```bash
# View billing
gcloud beta billing accounts list

# Set budget alerts
gcloud beta billing budgets create \
  --billing-account=BILLING_ACCOUNT_ID \
  --display-name="Cloud Run Budget" \
  --budget-amount=100
```

---

## Troubleshooting

### Issue: Container fails to start

**Check logs:**
```bash
gcloud run services logs read sports-tracker-api --region=us-central1 --limit=100
```

**Common causes:**
- Missing environment variables
- Port mismatch (must use $PORT)
- Memory limit too low
- Database connection issues

**Solution:**
```bash
# Increase memory
gcloud run services update sports-tracker-api --memory=8Gi --region=us-central1

# Check environment variables
gcloud run services describe sports-tracker-api --region=us-central1
```

### Issue: Timeout errors

**Solution:**
```bash
# Increase timeout (max 3600s = 1 hour)
gcloud run services update sports-tracker-api \
  --timeout=3600 \
  --region=us-central1
```

### Issue: GPU not detected

**Check:**
```bash
# View GPU logs
gcloud run services logs read sports-tracker-api-gpu --region=us-central1 | grep GPU

# Should see: "GPU Available: [PhysicalDevice(name='/physical_device:GPU:0', device_type='GPU')]"
```

**Solution:**
- Verify GPU region (not all regions have GPUs)
- Check Dockerfile uses GPU base image
- Ensure TensorFlow GPU is installed

### Issue: Cold starts too slow

**Solution:**
```bash
# Set minimum instances (costs more but faster)
gcloud run services update sports-tracker-api \
  --min-instances=1 \
  --region=us-central1

# For GPU, keep min-instances=0 to save costs
```

### Issue: Out of memory

**Check memory usage:**
```bash
# View metrics
gcloud monitoring time-series list \
  --filter='resource.type="cloud_run_revision"'
```

**Solution:**
```bash
# Increase memory
gcloud run services update sports-tracker-api \
  --memory=8Gi \
  --region=us-central1
```

---

## CI/CD Integration

### GitHub Actions

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Cloud Run

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - id: 'auth'
        uses: 'google-github-actions/auth@v1'
        with:
          credentials_json: '${{ secrets.GCP_SA_KEY }}'
      
      - name: 'Deploy to Cloud Run'
        run: |
          gcloud builds submit --config=cloudbuild.yaml
```

### GitLab CI

Create `.gitlab-ci.yml`:

```yaml
deploy:
  image: google/cloud-sdk:alpine
  script:
    - echo $GCP_SERVICE_KEY | base64 -d > ${HOME}/gcp-key.json
    - gcloud auth activate-service-account --key-file ${HOME}/gcp-key.json
    - gcloud builds submit --config=cloudbuild.yaml
  only:
    - main
```

---

## Testing Deployment

### 1. Health Check
```bash
curl https://YOUR-SERVICE-URL.run.app/health
```

### 2. API Documentation
```bash
open https://YOUR-SERVICE-URL.run.app/api/docs
```

### 3. Test Video Upload
```bash
# Get token
TOKEN=$(curl -s -X POST https://YOUR-SERVICE-URL.run.app/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","username":"test","password":"Test123","full_name":"Test"}' | \
  python -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

# Upload video
curl -X POST https://YOUR-SERVICE-URL.run.app/api/v1/videos/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@pushups.mp4" \
  -F "workout_type=pushups"

# Process video (sync endpoint for Cloud Run)
curl -X POST https://YOUR-SERVICE-URL.run.app/api/v1/videos/1/process-sync \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"workout_type":"pushup","options":{}}'
```

---

## Production Checklist

- [ ] Environment variables configured
- [ ] Secrets stored in Secret Manager
- [ ] Custom domain mapped (optional)
- [ ] CORS origins configured
- [ ] Monitoring and alerts set up
- [ ] Budget alerts configured
- [ ] Backup strategy for database
- [ ] SSL/TLS certificate (auto with Cloud Run)
- [ ] Rate limiting configured
- [ ] Load testing completed
- [ ] CI/CD pipeline set up
- [ ] Documentation updated
- [ ] Team access configured

---

## Quick Reference

### CPU Deployment
```bash
gcloud builds submit --config=cloudbuild.yaml
```

### GPU Deployment
```bash
gcloud builds submit --config=cloudbuild.gpu.yaml
```

### View Service URL
```bash
gcloud run services describe sports-tracker-api \
  --region=us-central1 \
  --format='value(status.url)'
```

### Scale Configuration
```bash
# Auto-scale between 0-10 instances
gcloud run services update sports-tracker-api \
  --min-instances=0 \
  --max-instances=10 \
  --region=us-central1
```

### Delete Service
```bash
gcloud run services delete sports-tracker-api --region=us-central1
```

---

## Support

- **Cloud Run Docs**: https://cloud.google.com/run/docs
- **Pricing**: https://cloud.google.com/run/pricing
- **Quotas**: https://cloud.google.com/run/quotas
- **Support**: https://cloud.google.com/support

---

**Last Updated:** November 9, 2025  
**Version:** 1.0.0  
**Status:** ✅ Production Ready

