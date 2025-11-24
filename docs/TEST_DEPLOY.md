# Test Deployment Checklist

## Pre-Deployment (Local)

### 1. Test Minimal App Locally
```powershell
cd C:\ETLStudio
python test_deploy_app.py
```

Visit: http://localhost:5001
- Should see: "✅ ETL Studio - Test Deployment Successful!"
- Test: http://localhost:5001/api/health
- Should return: `{"status": "ok", ...}`

**If works:** ✅ Ready for server deploy
**If fails:** ❌ Fix errors first

---

## Deployment to Production (37.97.190.49)

### 2. Create Minimal Package
```powershell
# Create deployment folder
New-Item -ItemType Directory -Force -Path "deploy_test"

# Copy only test files
Copy-Item test_deploy_app.py deploy_test/
Copy-Item backend/requirements.txt deploy_test/

# Create archive
Compress-Archive -Path deploy_test/* -DestinationPath etl_test_deploy.zip

# Upload to server via SFTP/FileZilla
```

### 3. Server Setup (SSH to 37.97.190.49)

**Check existing apps:**
```bash
# See what's running
ps aux | grep python
netstat -tulpn | grep LISTEN

# Note: Existing app should be on different port (NOT 5001)
```

**Deploy test app:**
```bash
# Create directory
mkdir -p /opt/etl_studio_test
cd /opt/etl_studio_test

# Upload etl_test_deploy.zip here (via SFTP)

# Unzip
unzip etl_test_deploy.zip

# Setup Python venv
python3 -m venv venv
source venv/bin/activate

# Install minimal dependencies (just Flask)
pip install flask

# Test run (foreground)
python test_deploy_app.py

# Should see:
# ETL STUDIO - TEST DEPLOYMENT
# Starting Flask on http://0.0.0.0:5001
```

**From another terminal (or browser):**
```bash
curl http://localhost:5001/api/health
# Should return: {"status": "ok", ...}

curl http://37.97.190.49:5001/api/health
# Should work if firewall allows port 5001
```

### 4. Create Systemd Service (Production)

**Create service file:**
```bash
sudo nano /etc/systemd/system/etl-studio-test.service
```

**Content:**
```ini
[Unit]
Description=ETL Studio Test Deployment
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/opt/etl_studio_test
Environment="PATH=/opt/etl_studio_test/venv/bin"
ExecStart=/opt/etl_studio_test/venv/bin/python test_deploy_app.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

**Enable and start:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable etl-studio-test
sudo systemctl start etl-studio-test

# Check status
sudo systemctl status etl-studio-test

# View logs
sudo journalctl -u etl-studio-test -f
```

### 5. Verify Deployment

**Check service running:**
```bash
sudo systemctl status etl-studio-test
# Should show: active (running)
```

**Test endpoints:**
```bash
curl http://localhost:5001/api/health
curl http://localhost:5001/api/info
```

**From your laptop:**
```powershell
Invoke-WebRequest http://37.97.190.49:5001/api/health
```

**Browser test:**
```
http://37.97.190.49:5001
```

Should see: "✅ ETL Studio - Test Deployment Successful!"

---

## Verification Checklist

- [ ] Local test works (http://localhost:5001)
- [ ] Server deployed (/opt/etl_studio_test/)
- [ ] Python venv created
- [ ] Test app runs manually
- [ ] Systemd service created
- [ ] Service starts automatically
- [ ] Port 5001 accessible from server
- [ ] Port 5001 accessible from external (if needed)
- [ ] Existing app still running (no conflict)
- [ ] Logs show no errors

---

## Troubleshooting

### Port Already in Use
```bash
# Check what's using port 5001
sudo lsof -i :5001
sudo netstat -tulpn | grep 5001

# If something else: Choose different port
# Edit test_deploy_app.py: app.run(port=5002)
```

### Firewall Blocks Port
```bash
# Check firewall
sudo ufw status

# Allow port 5001 (if using ufw)
sudo ufw allow 5001/tcp

# Or iptables
sudo iptables -A INPUT -p tcp --dport 5001 -j ACCEPT
```

### Permission Denied
```bash
# Fix ownership
sudo chown -R youruser:youruser /opt/etl_studio_test

# Or run service as root (not recommended)
# Edit service file: User=root
```

### Service Won't Start
```bash
# Check detailed logs
sudo journalctl -u etl-studio-test -n 50

# Test manually first
cd /opt/etl_studio_test
source venv/bin/activate
python test_deploy_app.py
# Fix any errors shown
```

---

## Rollback Plan

If test fails completely:

```bash
# Stop service
sudo systemctl stop etl-studio-test
sudo systemctl disable etl-studio-test

# Remove files
sudo rm -rf /opt/etl_studio_test
sudo rm /etc/systemd/system/etl-studio-test.service

# Reload systemd
sudo systemctl daemon-reload
```

Existing app should be unaffected!

---

## Next Steps (After Test Success)

1. ✅ Minimal Flask app works
2. ✅ Port 5001 confirmed available
3. ✅ Systemd service operational
4. ✅ No conflict with existing app
5. ⏳ Deploy full ETL Studio (same process)

Replace `test_deploy_app.py` with `backend/main.py` in production deployment.
