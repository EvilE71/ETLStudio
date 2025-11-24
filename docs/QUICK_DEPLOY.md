# Quick Reference: Development → Production

## Daily Workflow

### 1. LOCAL DEVELOPMENT
```powershell
cd C:\ETLStudio
.\venv\Scripts\Activate.ps1

# Make changes to code
# Edit: backend/etl/vending_pipeline.py

# Test locally
python test_vending_pipeline.py

# Test Flask API
python backend/main.py
# Visit: http://localhost:5001/api/health
```

### 2. VALIDATE BEFORE DEPLOY
```powershell
# Run quick deploy tests
python quick_deploy.py
# Choose option 2 (test only)
```

### 3. DEPLOY TO PRODUCTION

**Method 1: Git (Recommended)**
```powershell
# LOCAL
git add .
git commit -m "Add vending pipeline"
git push

# SERVER (SSH)
ssh user@37.97.190.49
cd /path/to/ETLStudio
git pull
sudo systemctl restart etl-studio
```

**Method 2: Manual Package**
```powershell
# LOCAL
python quick_deploy.py
# Choose option 1 (create .zip)

# Upload via FileZilla/SFTP to server
# SSH to server and unzip
sudo systemctl restart etl-studio
```

### 4. VERIFY PRODUCTION
```bash
curl http://37.97.190.49:5001/api/health
tail -f /path/to/ETLStudio/logs/etl_studio.log
```

---

## Configuration Changes (No Restart Needed)

### Edit Column Mappings
```powershell
# LOCAL
notepad data\projects\tata_vdp_telloport\mappings\column_mapping_users.json

# Validate JSON
python -m json.tool data\projects\tata_vdp_telloport\mappings\column_mapping_users.json

# Deploy
git add data/projects/tata_vdp_telloport/mappings/
git commit -m "Update user mappings"
git push

# SERVER (auto-pull or manual)
cd /path/to/ETLStudio
git pull
# NO RESTART NEEDED - Flask reads JSON on demand
```

### Edit Product Rename Mappings
```json
// data/projects/tata_vdp_telloport/mappings/product_rename.json
{
  "Old Product Name": "New Product Name",  // S4M can edit directly
  "HANDSCHOEN XXL": "Handschoen XXL"
}
```

Deploy same as above - no code restart!

---

## Emergency Rollback

```bash
# SERVER
cd /path/to/ETLStudio

# Git rollback
git log --oneline  # Find last working commit
git checkout abc123

sudo systemctl restart etl-studio

# Or restore from backup
tar -xzf backup_20251123.tar.gz
sudo systemctl restart etl-studio
```

---

## Monitoring

```bash
# Check service status
sudo systemctl status etl-studio

# View logs real-time
tail -f logs/etl_studio.log

# Check API health
curl http://37.97.190.49:5001/api/health

# List running processes
ps aux | grep python
```

---

## Files That Need Deployment

✅ **Always Deploy:**
- `backend/etl/*.py` - ETL modules
- `backend/main.py` - Flask app
- `backend/requirements.txt` - Dependencies

✅ **Deploy on Change:**
- `data/projects/*/mappings/*.json` - Column mappings
- `data/projects/*/project.json` - Project config

❌ **Never Deploy:**
- `venv/` - Python environment (recreate on server)
- `data/projects/*/sources/*.xlsx` - VDP files (upload separately)
- `logs/*.log` - Local logs
- `__pycache__/` - Python cache

---

## Production Server Setup (One-Time)

```bash
# SSH to server
ssh user@37.97.190.49

# Clone repo (first time)
git clone https://github.com/yourrepo/etlstudio.git
cd etlstudio

# Setup Python
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt

# Create systemd service
sudo nano /etc/systemd/system/etl-studio.service

# Enable and start
sudo systemctl enable etl-studio
sudo systemctl start etl-studio

# Check logs
sudo journalctl -u etl-studio -f
```

---

## Tips

1. **Test locally first** - Always!
2. **Small commits** - Easy to rollback
3. **Descriptive messages** - Know what changed
4. **Monitor logs** - Catch errors early
5. **Backup before risky changes**
