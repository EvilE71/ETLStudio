# 🔐 S4MTestScenarioApp - MyPersonalDeveloper Auth Integratie

**Datum:** 24 november 2025  
**Doel:** Vervang eigen auth systeem met centraal MyPersonalDeveloper platform

---

## 📊 Situatie Analyse

### Huidige Architectuur (S4MTestScenarioApp)
```
FastAPI Backend (localhost:8000)
├── AppUser model (eigen login accounts)
├── UserGroup model (Admin/Tester/Manager)
├── POST /login (bcrypt password check)
└── JWT/session management

React Frontend (localhost:3000)
└── Eigen LoginPage component
```

### Nieuwe Architectuur (MyPersonalDeveloper Integratie)
```
MyPersonalDeveloper Platform (localhost:5001)
├── Centraal auth systeem (Flask + SQLAlchemy)
├── Multi-tenant (Resellers → Tenants → Users)
├── Roles: platform_owner, reseller_admin, customer_owner, workspace_admin, workspace_user
├── Database: sqlite:///data/etl_studio.db
└── Proxy: /app/testing-app/* → http://localhost:3000

S4MTestScenarioApp
├── Backend: Validates sessions via platform API
├── Frontend: Redirects to platform login
└── Database: sqlite:///backend/test_app.db
```

---

## 🎯 Implementatie Opdracht

### STAP 1: Database Migratie

**TE VERWIJDEREN:**
```python
# In backend/app/models.py
class UserGroup(Base):  # ❌ VERWIJDEREN
    __tablename__ = "user_groups"
    ...

class AppUser(Base):  # ❌ VERWIJDEREN
    __tablename__ = "app_users"
    ...
```

**NIEUW TOEVOEGEN:**
```python
# In backend/app/models.py
from sqlalchemy.dialects.postgresql import UUID
import uuid

class PlatformUser(Base):
    """Link naar MyPersonalDeveloper users"""
    __tablename__ = "platform_users"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    platform_user_id = Column(String, unique=True, nullable=False)  # UUID van MyPersonalDeveloper
    email = Column(String, nullable=False)
    name = Column(String, nullable=False)
    role = Column(String, nullable=False)  # workspace_admin, workspace_user, etc.
    tenant_slug = Column(String, nullable=False)  # "s4m"
    last_synced = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
```

**MIGRATIE SCRIPT:**
```python
# backend/migrate_to_platform_auth.py
from app.db import make_engine, get_session
from app.models import Base
from sqlalchemy import text

def migrate():
    engine = make_engine()
    session = get_session()
    
    print("🔄 Migratie naar platform auth...")
    
    # 1. Backup oude data
    session.execute(text("""
        CREATE TABLE IF NOT EXISTS app_users_backup AS 
        SELECT * FROM app_users
    """))
    
    # 2. Drop oude tabellen
    session.execute(text("DROP TABLE IF EXISTS app_users"))
    session.execute(text("DROP TABLE IF EXISTS user_groups"))
    
    # 3. Create nieuwe tabel
    Base.metadata.create_all(engine)
    
    session.commit()
    print("✅ Migratie voltooid!")
    print("   - app_users → app_users_backup")
    print("   - user_groups → verwijderd")
    print("   + platform_users → aangemaakt")

if __name__ == "__main__":
    migrate()
```

---

### STAP 2: Backend Auth Dependency

**NIEUW BESTAND:** `backend/app/auth.py`
```python
from fastapi import Depends, HTTPException, Cookie, Request
from typing import Optional
import requests
from datetime import datetime

PLATFORM_URL = "http://localhost:5001"
ALLOWED_TENANT = "s4m"

async def get_current_user(request: Request):
    """
    Valideer session tegen MyPersonalDeveloper platform.
    
    Returns:
        dict: {
            "id": "uuid",
            "email": "user@s4m.nl",
            "name": "John Doe",
            "role": "workspace_admin",
            "tenant_id": "uuid",
            "tenant_slug": "s4m"
        }
    """
    # Haal session cookie
    session_cookie = request.cookies.get("session")
    
    if not session_cookie:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated. Please login via MyPersonalDeveloper."
        )
    
    # Valideer bij platform
    try:
        resp = requests.get(
            f"{PLATFORM_URL}/api/auth/me",
            cookies={"session": session_cookie},
            timeout=5
        )
        
        if resp.status_code != 200:
            raise HTTPException(401, "Invalid or expired session")
        
        user_data = resp.json()
        
        # Check tenant access
        if user_data.get("tenant_slug") != ALLOWED_TENANT:
            raise HTTPException(
                403, 
                f"Access denied. This app is for tenant '{ALLOWED_TENANT}' only."
            )
        
        # Check role permissions
        allowed_roles = ["platform_owner", "customer_owner", "workspace_admin", "workspace_user"]
        if user_data.get("role") not in allowed_roles:
            raise HTTPException(403, "Insufficient permissions")
        
        return user_data
        
    except requests.exceptions.RequestException as e:
        raise HTTPException(
            503, 
            "Cannot connect to authentication service. Is MyPersonalDeveloper running?"
        )

def require_role(*allowed_roles: str):
    """
    Decorator voor role-based access control.
    
    Gebruik:
        @app.get("/admin")
        def admin_endpoint(user = Depends(require_role("workspace_admin"))):
            ...
    """
    async def check_role(user: dict = Depends(get_current_user)):
        if user["role"] not in allowed_roles:
            raise HTTPException(403, f"Requires one of: {', '.join(allowed_roles)}")
        return user
    return check_role
```

---

### STAP 3: Update FastAPI Endpoints

**IN:** `backend/app/api.py`

```python
# TOEVOEGEN BOVENAAN:
from app.auth import get_current_user, require_role

# VERWIJDEREN:
# - LoginRequest model
# - @app.post("/login") endpoint
# - @app.get("/app_users") endpoints
# - @app.get("/user_groups") endpoints
# - @app.post("/init_groups") endpoint
# - Alle bcrypt imports

# UPDATE ALLE ENDPOINTS:

# VOOR:
@app.get("/test_scenarios")
def get_test_scenarios(db: Session = Depends(get_db)):
    ...

# NA:
@app.get("/test_scenarios")
async def get_test_scenarios(
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Logging voor audit trail
    print(f"📋 User {user['email']} accessed test scenarios")
    ...

# VOOR endpoints die admin rechten vereisen:
@app.delete("/test_scenarios/{scenario_id}")
async def delete_scenario(
    scenario_id: int,
    user: dict = Depends(require_role("workspace_admin", "customer_owner")),
    db: Session = Depends(get_db)
):
    print(f"🗑️ User {user['email']} deleting scenario {scenario_id}")
    ...
```

**VOORBEELDEN PER ENDPOINT TYPE:**
```python
# READ-ONLY (alle users):
@app.get("/test_scenarios")
async def get_scenarios(user = Depends(get_current_user), db = Depends(get_db)):
    ...

@app.get("/test_users")
async def get_test_users(user = Depends(get_current_user), db = Depends(get_db)):
    ...

# CREATE/UPDATE (workspace_admin of hoger):
@app.post("/test_scenarios")
async def create_scenario(
    scenario: TestScenarioCreate,
    user = Depends(require_role("workspace_admin", "customer_owner")),
    db = Depends(get_db)
):
    ...

# DELETE (alleen workspace_admin):
@app.delete("/test_scenarios/{id}")
async def delete_scenario(
    id: int,
    user = Depends(require_role("workspace_admin")),
    db = Depends(get_db)
):
    ...

# RESET DATABASE (alleen platform_owner):
@app.post("/reset_database")
async def reset_db(
    user = Depends(require_role("platform_owner")),
    db = Depends(get_db)
):
    ...
```

---

### STAP 4: Update CORS Settings

**IN:** `backend/app/api.py` of `backend/main.py`

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5001"],
    allow_credentials=True,  # 🔥 BELANGRIJK voor cookies!
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

### STAP 5: Frontend Auth Check

**TE VERWIJDEREN:**
```typescript
// frontend/src/components/LoginPage.tsx - HELE BESTAND VERWIJDEREN
// frontend/src/App.tsx - LoginPage import verwijderen
```

**AANPASSEN:** `frontend/src/App.tsx`

```typescript
import { useEffect, useState } from 'react';

function App() {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        checkAuth();
    }, []);

    async function checkAuth() {
        try {
            const response = await fetch('/api/auth/check', {
                credentials: 'include' // 🔥 BELANGRIJK voor cookies
            });

            if (response.status === 401) {
                // Redirect naar platform login
                const currentUrl = encodeURIComponent(window.location.pathname);
                window.location.href = `http://localhost:5001/login?redirect=/app/testing-app${currentUrl}`;
                return;
            }

            if (response.ok) {
                const userData = await response.json();
                setUser(userData);
            }
        } catch (error) {
            console.error('Auth check failed:', error);
            // Fallback naar platform
            window.location.href = 'http://localhost:5001/login?redirect=/app/testing-app';
        } finally {
            setLoading(false);
        }
    }

    if (loading) {
        return <div>Loading...</div>;
    }

    if (!user) {
        return <div>Redirecting to login...</div>;
    }

    return (
        <div className="App">
            <header>
                <h1>S4M Test Scenario App</h1>
                <div className="user-info">
                    Welcome, {user.name} ({user.role})
                    <button onClick={handleLogout}>Logout</button>
                </div>
            </header>
            {/* Rest van app */}
        </div>
    );
}

async function handleLogout() {
    // Logout via platform
    await fetch('http://localhost:5001/api/auth/logout', {
        method: 'POST',
        credentials: 'include'
    });
    window.location.href = 'http://localhost:5001/login';
}
```

**NIEUW ENDPOINT:** `backend/app/api.py`
```python
@app.get("/api/auth/check")
async def check_auth(user: dict = Depends(get_current_user)):
    """Frontend auth check endpoint"""
    return {
        "id": user["id"],
        "email": user["email"],
        "name": user["name"],
        "role": user["role"],
        "tenant": user["tenant_slug"]
    }
```

---

### STAP 6: Update Fetch Calls

**IN ALLE FRONTEND FILES:**

```typescript
// VOOR:
fetch('/api/test_scenarios')

// NA:
fetch('/api/test_scenarios', {
    credentials: 'include'  // 🔥 Altijd toevoegen!
})

// POST requests:
fetch('/api/test_scenarios', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',  // 🔥
    body: JSON.stringify(data)
})
```

**GLOBALE FETCH WRAPPER (optioneel):**
```typescript
// frontend/src/utils/api.ts
export async function apiFetch(url: string, options: RequestInit = {}) {
    return fetch(url, {
        ...options,
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json',
            ...options.headers
        }
    });
}

// Gebruik:
import { apiFetch } from './utils/api';
const response = await apiFetch('/api/test_scenarios');
```

---

## 🔧 MyPersonalDeveloper Platform Updates

**NIEUW ENDPOINT TOEVOEGEN:** `backend/app.py` in MyPersonalDeveloper

```python
@app.route('/api/auth/me', methods=['GET'])
@login_required
def get_current_user_api():
    """
    Return current user info for external apps.
    Used by S4MTestScenarioApp to validate sessions.
    """
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    tenant = None
    if user.tenant_id:
        tenant = db_session.query(Tenant).get(user.tenant_id)
    
    return jsonify({
        "id": str(user.id),
        "email": user.email,
        "name": f"{user.first_name} {user.last_name}",
        "role": user.role,
        "tenant_id": str(user.tenant_id) if user.tenant_id else None,
        "tenant_slug": tenant.slug if tenant else None,
        "tenant_name": tenant.name if tenant else None
    })
```

---

## 📋 Testing Checklist

### Pre-Migratie
- [ ] Backup `backend/test_app.db`
- [ ] MyPersonalDeveloper draait op `localhost:5001`
- [ ] Test user bestaat: `admin@s4m.nl` met role `workspace_admin`

### Migratie Uitvoeren
```powershell
cd C:\S4MTestScenarioApp\backend
python migrate_to_platform_auth.py
```

### Post-Migratie Tests
- [ ] Start beide servers: `.\scripts\dev-start.ps1`
- [ ] Navigeer naar `http://localhost:5001`
- [ ] Login met `admin@s4m.nl`
- [ ] Klik op "Testing App" tile
- [ ] Moet zonder extra login de app tonen
- [ ] Test scenario's bekijken (workspace_user mag dit)
- [ ] Test scenario verwijderen (alleen workspace_admin)
- [ ] Logout → moet redirecten naar platform login

### Error Scenarios
- [ ] Geen session cookie → redirect naar login
- [ ] Verkeerde tenant → 403 error
- [ ] Platform offline → 503 error met duidelijke message
- [ ] Expired session → redirect naar login

---

## 🎭 Role Mapping

| MyPersonalDeveloper Role | S4MTestScenario Permissie | Acties |
|--------------------------|---------------------------|--------|
| `platform_owner` | Super Admin | Alles + database reset |
| `customer_owner` | Manager | View all, export reports, manage budgets |
| `workspace_admin` | Admin | Create/Edit/Delete scenarios, users, config |
| `workspace_user` | Tester | Execute tests, view scenarios (read-only) |

**Implementatie:**
```python
# In elke endpoint:
if user["role"] == "workspace_user":
    # Read-only access
    pass
elif user["role"] in ["workspace_admin", "customer_owner"]:
    # Full CRUD
    pass
elif user["role"] == "platform_owner":
    # + Dangerous operations (reset db, etc.)
    pass
```

---

## 🚨 Belangrijke Aandachtspunten

### 1. TestUser vs Platform User
```python
# TestUser = Test persona's (blijven bestaan!)
class TestUser(Base):
    first_name = "John"
    last_name = "Doe"
    badge_number = "12345"
    is_real = False  # Dummy data voor tests

# Platform User = Echte login accounts (nieuwe bron)
# Deze komen uit MyPersonalDeveloper.users tabel
```

### 2. Session Cookie Domain
- MyPersonalDeveloper set cookie voor `localhost`
- S4MTestScenarioApp moet deze kunnen lezen
- Beide moeten op `localhost` draaien (niet `127.0.0.1`)

### 3. CORS Credentials
**OVERAL `credentials: 'include'` toevoegen!**

### 4. Backwards Compatibility
```python
# Optioneel: Sync endpoint voor user cache
@app.post("/api/sync_users")
async def sync_platform_users(
    user = Depends(require_role("workspace_admin")),
    db = Depends(get_db)
):
    """Sync all S4M users from platform to local cache"""
    resp = requests.get(
        "http://localhost:5001/api/users?tenant=s4m",
        cookies={"session": request.cookies.get("session")}
    )
    
    platform_users = resp.json()
    
    for pu in platform_users:
        existing = db.query(PlatformUser).filter_by(
            platform_user_id=pu["id"]
        ).first()
        
        if existing:
            existing.email = pu["email"]
            existing.name = pu["name"]
            existing.role = pu["role"]
            existing.last_synced = datetime.utcnow()
        else:
            new_user = PlatformUser(**pu)
            db.add(new_user)
    
    db.commit()
    return {"synced": len(platform_users)}
```

---

## 📞 Support

**Bij problemen:**
1. Check console logs in browser (F12)
2. Check FastAPI logs (`localhost:8000/docs`)
3. Check MyPersonalDeveloper logs
4. Verify beide servers draaien
5. Test session cookie in DevTools → Application → Cookies

**Common Issues:**
- `401 Unauthorized` → Session expired, herlogin
- `403 Forbidden` → Verkeerde tenant of role
- `503 Service Unavailable` → Platform offline
- CORS errors → `credentials: 'include'` vergeten

---

## ✅ Success Criteria

- [x] Geen eigen login screen meer in S4MTestScenarioApp
- [x] Single sign-on via MyPersonalDeveloper werkt
- [x] Role-based permissions worden gerespecteerd
- [x] Session cookies worden correct gedeeld
- [x] Logout werkt en redirected naar platform
- [x] Alle endpoints zijn beveiligd met `get_current_user()`
- [x] TestUser model blijft intact (die zijn voor test data, niet auth)

---

**Implementatie tijd:** ~2-3 uur  
**Testing tijd:** ~1 uur  
**Totaal:** Half dagdeel werk

Succes! 🚀
