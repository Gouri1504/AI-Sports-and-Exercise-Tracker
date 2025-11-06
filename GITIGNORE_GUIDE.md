# 📝 .gitignore Guide

## ✅ What Was Created

I created a comprehensive `.gitignore` file that protects your repository from unnecessary files.

---

## 🛡️ What Gets Ignored

### 1. **Python Files**
- `__pycache__/` - Compiled Python bytecode
- `*.pyc`, `*.pyo` - Python cache files
- `*.egg-info/` - Package metadata
- `build/`, `dist/` - Build artifacts

**Why?** These are generated automatically and differ on each machine.

### 2. **Virtual Environments**
- `venv/`, `env/`, `.venv/`
- All virtual environment folders

**Why?** Each developer creates their own virtual environment. These are HUGE and unnecessary in git.

### 3. **Data Files**
- `data/uploads/*` - Uploaded workout videos
- `data/videos/*` - Sample videos
- `data/models/*` - AI model cache
- `*.mp4`, `*.avi`, `*.mov` - Video files

**Why?** Videos are large (100MB+) and shouldn't be in version control. Use `.gitkeep` to track empty folders.

### 4. **Databases**
- `*.db`, `*.sqlite`, `*.sqlite3`
- Database files

**Why?** Databases are generated at runtime and can be large. Each environment should have its own.

### 5. **Secrets**
- `.env` - Environment variables (API keys, secrets)
- `secrets.json`, `credentials.json`
- `*.pem`, `*.key` - Private keys

**Why?** ⚠️ **NEVER commit secrets to git!** This prevents accidental exposure of API keys.

### 6. **Logs**
- `logs/*.log`
- `*.log`
- `celery.log`, `flower.log`

**Why?** Logs are runtime artifacts and can be gigabytes in size.

### 7. **IDE Files**
- `.vscode/`, `.idea/` - IDE settings
- `*.swp`, `*.swo` - Vim swap files
- `.DS_Store` - macOS folder metadata

**Why?** Each developer uses different editors with different settings.

### 8. **Generated Files**
- `*_analysis.json` - Analysis results
- `pushups_analysis.json` - Generated reports
- `dump.rdb` - Redis snapshots

**Why?** These are outputs, not source code.

---

## ✅ What Gets Tracked

### Source Code
- ✅ All `.py` files
- ✅ All `.sh` files
- ✅ Configuration templates

### Configuration
- ✅ `requirements.txt`
- ✅ `setup.py`
- ✅ `docker-compose.yml`
- ✅ `.env.example` (template, not actual .env)

### Documentation
- ✅ `README.md`
- ✅ `CURL_COMMANDS.md`
- ✅ All markdown files

### Structure
- ✅ `.gitkeep` files (to track empty directories)

---

## 🚀 Using Git

### First Time Setup

```bash
# Initialize git repository
git init

# Add all files (respecting .gitignore)
git add .

# Check what will be committed
git status

# Commit
git commit -m "Initial commit: AI Sports Tracker"

# Add remote (GitHub, GitLab, etc.)
git remote add origin https://github.com/yourusername/ai-sports-tracker.git

# Push to remote
git push -u origin main
```

### Daily Workflow

```bash
# See what changed
git status

# Add changes
git add src/api/routers/workouts.py

# Or add all changes
git add .

# Commit with message
git commit -m "Added new workout endpoint"

# Push to remote
git push
```

---

## 📁 Directory Structure (Git-Tracked)

```
✅ Tracked by Git:
├── .gitignore                    # This file!
├── README.md
├── requirements.txt
├── start_api.sh
├── TEST_API.sh
├── CURL_COMMANDS.md
├── src/
│   ├── api/                     # All Python files
│   ├── detectors/
│   ├── ui/
│   └── utils/
├── data/
│   ├── uploads/.gitkeep         # Empty directory marker
│   ├── videos/.gitkeep
│   └── models/.gitkeep
└── .env.example                 # Template only

❌ NOT Tracked (Ignored):
├── .env                         # Your actual secrets
├── venv/                        # Virtual environment
├── __pycache__/                 # Python cache
├── logs/                        # Log files
├── data/
│   ├── uploads/*.mp4            # Uploaded videos
│   ├── videos/*.mp4             # Video files
│   └── workouts.db              # Database
└── *.pyc                        # Compiled Python
```

---

## 🎯 Best Practices

### 1. **Never Commit Secrets**
```bash
# ❌ BAD - This exposes your API key!
git add .env

# ✅ GOOD - Use .env.example as template
git add .env.example
```

### 2. **Keep .gitignore Updated**
When you add new types of files that shouldn't be tracked:
```bash
# Add to .gitignore
echo "new_folder/" >> .gitignore
git add .gitignore
git commit -m "Update gitignore"
```

### 3. **Check Before Committing**
```bash
# Always check what you're about to commit
git status
git diff

# Make sure no secrets or large files
git add .
git status  # Review the list!
```

### 4. **Use .gitkeep for Empty Directories**
Git doesn't track empty directories, so we use `.gitkeep`:
```bash
# Create empty directory with marker
mkdir -p data/new_folder
touch data/new_folder/.gitkeep
git add data/new_folder/.gitkeep
```

---

## 🔍 Testing Your .gitignore

### Check What Would Be Committed
```bash
# See what's tracked
git status

# See what's ignored
git status --ignored

# Test if specific file is ignored
git check-ignore -v data/uploads/video.mp4
```

### Common Checks
```bash
# Should be IGNORED (not show up):
git check-ignore -v .env                    # ✅ Should be ignored
git check-ignore -v data/uploads/test.mp4   # ✅ Should be ignored
git check-ignore -v venv/                   # ✅ Should be ignored
git check-ignore -v logs/app.log            # ✅ Should be ignored

# Should be TRACKED (should NOT be ignored):
git check-ignore -v src/api/main.py         # ❌ Should NOT be ignored
git check-ignore -v README.md               # ❌ Should NOT be ignored
```

---

## 🐛 Troubleshooting

### Problem: Git is tracking files that should be ignored

**Solution 1: Remove from git (keep file locally)**
```bash
# Remove from git but keep on disk
git rm --cached filename
git commit -m "Remove tracked file"
```

**Solution 2: Remove entire directory from tracking**
```bash
git rm -r --cached venv/
git commit -m "Stop tracking venv"
```

### Problem: .gitignore not working

**Solution: Clear git cache**
```bash
# Remove everything from git cache
git rm -r --cached .

# Re-add everything (respecting .gitignore)
git add .

# Commit
git commit -m "Fix .gitignore"
```

### Problem: Accidentally committed .env file

**Solution: Remove from git history**
```bash
# Remove from current commit
git rm --cached .env
git commit --amend

# If already pushed - use git-filter-branch or BFG Repo Cleaner
# (More complex - Google for instructions)
```

---

## 📊 File Size Limits

### GitHub Limits
- Single file: **100MB** (hard limit)
- Repository: **1GB recommended**, 5GB soft limit
- Large files: Use Git LFS (Large File Storage)

### What This Means
- ✅ Source code: Always fine (usually < 1MB per file)
- ⚠️ Videos: Usually 10-100MB - DON'T commit!
- ⚠️ AI models: Can be 50MB-500MB - DON'T commit!
- ⚠️ Databases: Can grow large - DON'T commit!

---

## 💡 Pro Tips

### 1. **Global .gitignore**
Create a global ignore file for personal preferences:
```bash
# Create global gitignore
git config --global core.excludesfile ~/.gitignore_global

# Add personal preferences
echo ".DS_Store" >> ~/.gitignore_global
echo ".vscode/" >> ~/.gitignore_global
```

### 2. **Template for New Projects**
Save this `.gitignore` as a template for future projects!

### 3. **Check Repository Size**
```bash
# See repository size
du -sh .git

# See largest files
git rev-list --objects --all | \
  git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | \
  awk '/^blob/ {print substr($0,6)}' | \
  sort --numeric-sort --key=2 | \
  tail -10
```

### 4. **Pre-commit Hooks**
Set up hooks to prevent committing secrets:
```bash
# Install pre-commit
pip install pre-commit

# Add to .pre-commit-config.yaml
# Will check for secrets before each commit
```

---

## 📚 Resources

- [GitHub .gitignore templates](https://github.com/github/gitignore)
- [Git documentation](https://git-scm.com/doc)
- [.gitignore generator](https://www.toptal.com/developers/gitignore)

---

## ✅ Summary

Your `.gitignore` is now set up to:
- ✅ Protect secrets (`.env`, API keys)
- ✅ Exclude large files (videos, databases)
- ✅ Ignore build artifacts (`__pycache__`, `*.pyc`)
- ✅ Skip environment-specific files (venv, IDE settings)
- ✅ Keep logs out of version control

**Result**: Clean repository with only source code and documentation! 🎉

---

**Need to modify?** Just edit `.gitignore` and commit the changes!

