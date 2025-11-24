# ETL Studio - Deployment Guide

## Environment Setup

### LOCAL/DEVELOPMENT (Your laptop)
- **Purpose**: Development, testing, debugging
- **Location**: `C:\ETLStudio\`
- **Python**: Local venv
- **Data**: Test data in `data/projects/`
- **Server**: Flask dev server (localhost:5001)

### PRODUCTION (Server 37.97.190.49)
- **Purpose**: Live ETL execution for TaTa go-live
- **Location**: `/path/to/ETLStudio/` (Linux) or `C:\ETLStudio\` (Windows)
- **Python**: Production venv
- **Data**: Real VDP exports
- **Server**: Production Flask (37.97.190.49:5001)

---

## Deployment Workflow

### Option A: Git-Based (Recommended)
```
[LOCAL]                    [GIT REPO]                [PRODUCTION]
  Edit code     →  git push  →  GitHub/GitLab  ←  git pull  ←  Server
  Test locally              (Version control)         Deploy
```

**Advantages:**
- ✅ Version control
- ✅ Rollback mogelijk
- ✅ Track changes
- ✅ Collaboration ready

**Setup:**
```powershell
# On LOCAL
git init
git add .
git commit -m "Initial ETL Studio setup"
git remote add origin https://github.com/yourrepo/etlstudio.git
git push -u origin main

# On PRODUCTION
git clone https://github.com/yourrepo/etlstudio.git
cd etlstudio
```

### Option B: FTP/SFTP (Simple)
```
[LOCAL]           [SFTP]           [PRODUCTION]
  Edit code  →  FileZilla  →  Server (37.97.190.49)
  Test              Upload          Restart service
```

**Advantages:**
- ✅ Simple (no git learning curve)
- ✅ Direct file transfer

**Disadvantages:**
- ❌ No version control
- ❌ Manual sync
- ❌ Risk of overwriting

### Option C: rsync (Efficient)
```powershell
# Sync local → server (only changed files)
rsync -avz --exclude 'venv' --exclude '__pycache__' \
  C:\ETLStudio\ user@37.97.190.49:/path/to/ETLStudio/
```

---

## File Structure (What to deploy)

### ✅ DEPLOY TO PRODUCTION
```
backend/
  etl/
    *.py                    # All ETL modules
  main.py                   # Flask app
  requirements.txt          # Python dependencies

data/
  projects/
    tata_vdp_telloport/
      mappings/*.json       # Column mappings (EDITABLE)
      targets/*.json        # Target schemas
      project.json          # Project metadata
  
.env                        # Environment config (SERVER SPECIFIC)
```

### ❌ DO NOT DEPLOY
```
venv/                       # Local Python environment (recreate on server)
__pycache__/               # Python cache
*.pyc                      # Compiled Python
data/projects/*/sources/   # Test data (use real VDP exports on server)
data/projects/*/outputs/   # Generated files (server creates these)
logs/*.log                 # Local logs
.git/                      # Git metadata (if using Option A)
```

---

## Deployment Steps

### Step 1: Prepare Local Code
```powershell
# Test everything works locally
cd C:\ETLStudio
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
python backend/main.py

# Test: http://localhost:5001/api/health
# Should return: {"status": "ok"}
```

### Step 2: Create .gitignore (if using Git)
```
# Python
venv/
__pycache__/
*.pyc
*.pyo
*.pyd
.Python

# Data (environment-specific)
data/projects/*/sources/
data/projects/*/outputs/
data/uploads/
data/processed/
logs/*.log

# Environment
.env.local

# IDE
.vscode/
.idea/
```

### Step 3: Deploy Code

**Option A: Git**
```powershell
# LOCAL
git add .
git commit -m "Update: Add vending pipeline"
git push

# PRODUCTION (SSH to server)
cd /path/to/ETLStudio
git pull
```

**Option B: SFTP**
```
FileZilla:
- Host: 37.97.190.49
- User: [your_user]
- Upload: backend/, data/projects/*/mappings/
```

**Option C: rsync**
```powershell
rsync -avz --exclude 'venv' --exclude '__pycache__' --exclude 'data/projects/*/sources/' `
  C:\ETLStudio\ user@37.97.190.49:/path/to/ETLStudio/
```

### Step 4: Setup Production Environment (First Time Only)
```bash
# SSH to server
ssh user@37.97.190.49

cd /path/to/ETLStudio

# Create Python venv
python3 -m venv venv
source venv/bin/activate  # Linux
# or: .\venv\Scripts\Activate.ps1  # Windows

# Install dependencies
pip install -r backend/requirements.txt

# Create production .env
cat > .env << EOF
FLASK_ENV=production
UPLOAD_FOLDER=/path/to/ETLStudio/data/uploads
PROCESSED_FOLDER=/path/to/ETLStudio/data/processed
LOG_FILE=/path/to/ETLStudio/logs/etl_studio.log
EOF

# Create data directories
mkdir -p data/uploads data/processed logs
```

### Step 5: Restart Production Server
```bash
# Find running Flask process
ps aux | grep main.py

# Kill old process
kill [PID]

# Start new process (background)
nohup python backend/main.py > logs/flask.log 2>&1 &

# Or use systemd service (recommended)
sudo systemctl restart etl-studio
```

---

## Testing Workflow

### Local Testing (Before Deployment)
```powershell
# 1. Test individual modules
python test_vending_pipeline.py
python view_column_mappings.py users

# 2. Test API endpoints
Invoke-WebRequest http://localhost:5001/api/health
Invoke-WebRequest http://localhost:5001/api/projects

# 3. Test full pipeline
python -c "from backend.etl.vending_pipeline import VendingPipeline; ..."
```

### Production Validation (After Deployment)
```bash
# SSH to server
ssh user@37.97.190.49

# Check service running
curl http://localhost:5001/api/health

# Check logs
tail -f logs/etl_studio.log

# Test specific endpoint
curl http://37.97.190.49:5001/api/projects
```

---

## Systemd Service (Production - Recommended)

Create: `/etc/systemd/system/etl-studio.service`

```ini
[Unit]
Description=ETL Studio Flask Application
After=network.target

[Service]
Type=simple
User=etluser
WorkingDirectory=/path/to/ETLStudio
Environment="PATH=/path/to/ETLStudio/venv/bin"
ExecStart=/path/to/ETLStudio/venv/bin/python backend/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Commands:**
```bash
sudo systemctl enable etl-studio   # Auto-start on boot
sudo systemctl start etl-studio    # Start service
sudo systemctl restart etl-studio  # Restart after deploy
sudo systemctl status etl-studio   # Check status
sudo journalctl -u etl-studio -f   # View logs
```

---

## Quick Deployment Checklist

### Every Update:
- [ ] Test locally: `python backend/main.py`
- [ ] Validate endpoints: `http://localhost:5001/api/health`
- [ ] Commit changes (if Git): `git commit -m "Update"`
- [ ] Deploy to server (Git/SFTP/rsync)
- [ ] Restart production: `systemctl restart etl-studio`
- [ ] Validate production: `curl http://37.97.190.49:5001/api/health`
- [ ] Check logs: `tail -f logs/etl_studio.log`

### Configuration Changes (mappings/*.json):
- [ ] Edit JSON locally
- [ ] Validate JSON syntax: `python -m json.tool mappings/file.json`
- [ ] Deploy to server
- [ ] **NO restart needed** (Flask reads files on demand)

### Data Changes (VDP exports):
- [ ] Upload to server: `data/projects/tata_vdp_telloport/sources/`
- [ ] No code deployment needed

---

## Rollback Strategy

### Git-Based:
```bash
# View commit history
git log --oneline

# Rollback to previous version
git checkout [commit_hash]

# Or revert specific commit
git revert [commit_hash]
```

### Manual Backup:
```bash
# Before each deploy
tar -czf backup_$(date +%Y%m%d_%H%M%S).tar.gz backend/ data/projects/

# Rollback if needed
tar -xzf backup_20251123_143000.tar.gz
```

---

## Monitoring

### Health Check Endpoint:
```python
# backend/main.py already has:
@app.route('/api/health')
def health():
    return jsonify({"status": "ok", "version": "1.0", "timestamp": datetime.now().isoformat()})
```

### Log Monitoring:
```bash
# Real-time logs
tail -f logs/etl_studio.log

# Search for errors
grep ERROR logs/etl_studio.log

# Last 100 lines
tail -100 logs/etl_studio.log
```

### Uptime Monitoring (Optional):
- UptimeRobot: Ping `http://37.97.190.49:5001/api/health` every 5 minutes
- Email alert if down

---

## Best Practices

1. **Always test locally first**
2. **Use Git for version control** (even if solo)
3. **Keep mappings editable** (JSON, not code)
4. **Separate data from code** (don't commit VDP exports)
5. **Automate deployment** (script or CI/CD later)
6. **Monitor logs** (errors visible immediately)
7. **Backup before risky changes**

---

## Next Steps

1. Choose deployment method (Git recommended)
2. Setup production environment
3. Create systemd service
4. Test deploy once
5. Document server credentials (secure location)
