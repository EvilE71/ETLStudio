# ETL Studio - Product Backlog

## Epic 1: Multi-Tenant Architecture 🏢

### User Story 1.1: Tenant Management
**Als** Platform Beheerder  
**Wil ik** tenants kunnen aanmaken en beheren  
**Zodat** elke klant (TaTa, S4M, etc.) geïsoleerd kan werken  

**Acceptatie Criteria:**
- [ ] Tenant kan worden aangemaakt met: naam, subdomain, logo
- [ ] Elke tenant heeft eigen database schema
- [ ] Tenant data is volledig geïsoleerd
- [ ] Tenant kan eigen thema instellen
- [ ] Tenant logo wordt getoond in navigatie

**Technisch:**
- Database: `tenants` tabel met id, name, subdomain, logo_path, theme_json
- Middleware: Detect tenant via subdomain of session
- Storage: `data/tenants/{tenant_id}/` voor data isolatie

---

### User Story 1.2: User Roles & Permissions
**Als** Systeem  
**Wil ik** verschillende gebruikersrollen ondersteunen  
**Zodat** toegang granulair gecontroleerd kan worden  

**Rollen (te definiëren door Erwin):**

#### 🔴 Platform Admin (jij - Erwin)
- Kan tenants aanmaken/verwijderen
- Kan alle projects zien
- Kan system settings wijzigen
- Toegang tot alle data

#### 🟠 Tenant Admin (bijv. TaTa Manager)
- Kan alleen eigen tenant zien
- Kan gebruikers binnen tenant beheren
- Kan projects aanmaken
- Kan tenant thema aanpassen

#### 🟡 Data Steward (bijv. S4M medewerker)
- Kan data uploaden
- Kan validatie issues reviewen
- Kan data quality rapporten zien
- Kan transformatie regels aanpassen (met approval)

#### 🟢 Viewer (bijv. TaTa gebruiker)
- Kan alleen rapporten bekijken
- Kan geen data wijzigen
- Read-only toegang tot outputs

**Technisch:**
- Tabel: `users` (email, password_hash, role, tenant_id)
- Tabel: `permissions` (role, resource, action)
- Decorator: `@require_role('data_steward')`

---

## Epic 2: Branding & Theming 🎨

### User Story 2.1: Tenant-Specific Theme
**Als** Tenant Admin  
**Wil ik** mijn eigen kleuren en logo instellen  
**Zodat** de app mijn bedrijfsidentiteit weerspiegelt  

**Acceptatie Criteria:**
- [ ] Theme instellingen per tenant (niet globaal)
- [ ] Logo upload (PNG/SVG, max 500KB)
- [ ] Preview van logo in navigatie
- [ ] Export/Import theme JSON

**Technisch:**
- Database: `tenant_themes` tabel
- Storage: `data/tenants/{tenant_id}/branding/logo.png`
- API: `/api/tenants/{id}/theme`, `/api/tenants/{id}/logo`

---

### User Story 2.2: White-Label Option
**Als** Platform Admin  
**Wil ik** ETL Studio volledig white-label kunnen maken  
**Zodat** ik het kan doorverkopen als eigen product  

**Acceptatie Criteria:**
- [ ] Platform naam configureerbaar
- [ ] Favicon uploaden
- [ ] Email templates met tenant branding
- [ ] "Powered by" footer verbergen (optioneel)

---

## Epic 3: Authentication & Authorization 🔐

### User Story 3.1: Login System
**Als** Gebruiker  
**Wil ik** kunnen inloggen met email/wachtwoord  
**Zodat** mijn data veilig is  

**Acceptatie Criteria:**
- [ ] Login pagina met email/password
- [ ] Password hashing (bcrypt)
- [ ] Session management (Flask-Login)
- [ ] Remember me optie
- [ ] Password reset via email

**Technisch:**
- Library: Flask-Login, Flask-Bcrypt
- Database: `users` tabel
- Routes: `/login`, `/logout`, `/register`, `/reset-password`

---

### User Story 3.2: SSO Integration (Future)
**Als** Enterprise Klant  
**Wil ik** inloggen via Microsoft/Google SSO  
**Zodat** gebruikers geen apart wachtwoord nodig hebben  

**Technisch:**
- OAuth2 flow
- Azure AD / Google Workspace integratie

---

## Epic 4: Project-Level Theming 🎨

### User Story 4.1: Project Theme Inheritance
**Als** Data Steward  
**Wil ik** per project een eigen thema kunnen instellen  
**Zodat** verschillende projecten visueel onderscheiden worden  

**Acceptatie Criteria:**
- [ ] Project kan tenant theme overnemen (default)
- [ ] Project kan eigen kleuren instellen
- [ ] Project badge/tag met kleur
- [ ] Theme switcher in project view

**Technisch:**
- Database: `project_themes` tabel
- Fallback: Project theme → Tenant theme → Platform theme

**Voorbeeld:**
```
Tenant: TaTa Steel (blauw/oranje)
├── Project: VDP → TelloPort (behoud TaTa thema)
├── Project: Safety Reports (rood thema voor urgentie)
└── Project: Inventory (groen thema voor voorraad)
```

---

## Database Schema Ontwerp

```sql
-- Tenants (klanten van PersonalDeveloper)
CREATE TABLE tenants (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    subdomain VARCHAR(50) UNIQUE,  -- tata.etl.mypersonaldeveloper.com
    logo_path VARCHAR(500),
    theme_json TEXT,
    created_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Users (binnen tenants)
CREATE TABLE users (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,  -- platform_admin, tenant_admin, data_steward, viewer
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    created_at TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Projects (ETL projecten binnen tenants)
CREATE TABLE projects (
    id UUID PRIMARY KEY,
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    theme_json TEXT,  -- Optional override
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP,
    status VARCHAR(50)  -- active, archived, deleted
);

-- User Activity Log
CREATE TABLE activity_log (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    tenant_id UUID REFERENCES tenants(id),
    action VARCHAR(100),  -- login, upload, transform, export
    resource VARCHAR(255),
    timestamp TIMESTAMP,
    ip_address VARCHAR(50)
);
```

---

## Prioriteit & Planning

### 🔥 **FASE 1 - MVP (Deze Week)**
- ✅ Basic theme system (DONE!)
- ✅ Database per project (DONE!)
- ✅ File upload (DONE!)
- ⏳ Login systeem (simpel)
- ⏳ User roles (basis)

### 🚀 **FASE 2 - Multi-Tenant (Volgende Week)**
- Tenant management
- Tenant isolation
- Logo upload
- Tenant-specific theme

### 🎯 **FASE 3 - Enterprise (Later)**
- SSO integration
- Advanced permissions
- Audit logging
- White-label options

---

## Vragen voor Erwin:

### 1. **Rollen - Klopt deze indeling?**
- Platform Admin (jij)
- Tenant Admin (TaTa manager)
- Data Steward (S4M medewerker)
- Viewer (read-only)

**Wat mag elk doen?** (vul aan)

### 2. **Tenant Structuur**
- Is TaTa Steel één tenant?
- Is S4M een aparte tenant?
- Of is elke klant van TaTa een tenant?

### 3. **Subdomain Strategy**
- `tata.etl.mypersonaldeveloper.com`
- `s4m.etl.mypersonaldeveloper.com`
- Of alles onder `etl.mypersonaldeveloper.com` met login switch?

### 4. **Logo Requirements**
- Maximale grootte? (500KB OK?)
- Formaten: PNG, SVG, JPEG?
- Waar moet logo zichtbaar zijn? (Navbar, Login, Reports?)

---

## Implementatie Voorstel

**Zal ik beginnen met:**

**A. Login Systeem (2 uur)**
- Login/Logout
- User tabel
- Session management
- Basic role check

**B. Tenant Management (3 uur)**
- Tenant CRUD
- Logo upload
- Tenant theme override
- Data isolation

**C. Blijf doorwerken aan Pipelines**
- Focus op ETL logica
- Auth komt later

**Wat kies je? (A, B, of C)**
