# 🚀 MyPersonalDeveloper Platform - Quick Start

## Eenvoudig Starten

### Optie 1: Dubbelklik (Makkelijkst) ✅
1. Dubbelklik op **`start.bat`** in Windows Verkenner
2. Een PowerShell venster opent automatisch
3. Server start op http://localhost:5001
4. Open je browser en ga naar de URL

### Optie 2: PowerShell
1. Open PowerShell (Windows-toets → typ "PowerShell" → Enter)
2. Navigeer naar de folder:
   ```powershell
   cd C:\ETLStudio
   ```
3. Start het script:
   ```powershell
   .\start.ps1
   ```

### Optie 3: Command Prompt
1. Open CMD (Windows-toets → typ "cmd" → Enter)
2. Navigeer naar de folder:
   ```cmd
   cd C:\ETLStudio
   ```
3. Start:
   ```cmd
   start.bat
   ```

## 🌐 Toegang

Na opstarten:
- **Homepage**: http://localhost:5001
- **Login**: http://localhost:5001/login
- **Theme Manager**: http://localhost:5001/settings/theme

## 🔐 Login Credentials

**S4M Admin** (Customer Owner - kan themes bewerken):
- Email: `admin@s4m.nl`
- Password: `S4M2025!`

**Standaard User**:
- Email: `erwin.schmidt@invest-it.nl`
- Password: `ChangeMeNow123!`

## 📱 Beschikbare Apps

1. **⚡ ETL Studio** - Data pipelines
2. **🧪 Testing App** - Test scenario's (proxied naar port 3000)
3. **👥 CRM Studio** - Customer Relationship Management (deploy)
4. **🎨 Theme Manager** - Platform branding aanpassen (alleen admins)
5. **📋 Project Manager** - Project management (deploy)

## ⚙️ Wat doet het start script?

1. ✅ Controleert Python installatie
2. ✅ Activeert virtual environment (indien aanwezig)
3. ✅ Checkt of database bestaat
4. ✅ Stopt eventuele oude server op port 5001
5. ✅ Start Flask server
6. ✅ Toont alle toegangsinformatie

## 🛑 Server Stoppen

Druk op **CTRL+C** in het PowerShell venster

## 🐛 Problemen?

**Server start niet:**
- Check of Python geïnstalleerd is: `python --version`
- Controleer of port 5001 vrij is
- Run: `python -m pip install -r requirements.txt`

**Database errors:**
- Run migratie: `python migrate_themes.py`
- Maak S4M tenant: `python create_s4m_tenant.py`

**Import errors:**
- Installeer dependencies: `pip install -r requirements.txt`

## 📁 Project Structuur

```
C:\ETLStudio\
├── start.ps1          ← PowerShell start script
├── start.bat          ← Windows batch file (dubbelklik!)
├── app.py             ← Flask applicatie
├── backend\           ← Backend code
│   ├── models.py      ← Database models
│   ├── theme_service.py
│   └── auth_service.py
├── frontend\          ← Templates en static files
│   ├── templates\
│   └── static\
├── data\              ← Database en uploads
│   ├── etl_studio.db
│   └── uploads\
└── requirements.txt   ← Python dependencies
```

## 🎨 Theme Manager Gebruiken

1. Login als admin (admin@s4m.nl)
2. Klik op **🎨 Theme Manager** tile
3. Kies niveau:
   - **Platform-wide** (alleen Platform Owner)
   - **Mijn Organisatie** (Customer Owner)
   - **Per App** (ETL Studio, Testing App, etc.)
4. Pas aan:
   - 9 kleuren met color pickers
   - Font family en sizes
   - Spacing en border radius
   - Upload logo (PNG/SVG/JPG, max 500KB)
5. Klik **Save Theme**
6. Refresh browser om te zien

## 📦 Virtual Environment (Optioneel)

Voor een schonere installatie:

```powershell
# Maak virtual environment
python -m venv venv

# Activeer
.\venv\Scripts\Activate.ps1

# Installeer dependencies
pip install -r requirements.txt

# Start server
python app.py
```

Het start script activeert automatisch de venv als deze bestaat.

---

**Veel succes! 🚀**
