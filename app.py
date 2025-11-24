"""
ETL Studio - Main Flask Application
With Design System and Theme Management
"""

from flask import Flask, request, jsonify, render_template, send_from_directory, session, redirect, url_for
from flask_cors import CORS
from pathlib import Path
import json
import uuid
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename

from backend.etl.project_database import ProjectDatabase
from backend.etl.schema_detector import SchemaDetector
from backend.models import init_db, get_session, User
from backend.auth_service import AuthService, login_required, role_required, permission_required

app = Flask(__name__, 
            static_folder='frontend/static',
            template_folder='frontend/templates')
CORS(app)

# Secret key for sessions
app.secret_key = 'dev_secret_key_CHANGE_IN_PRODUCTION_12345678'  # TODO: Load from env
app.config['SESSION_COOKIE_SECURE'] = False  # Set True in production with HTTPS
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)

# Initialize database
init_db()
db_session = get_session()
auth_service = AuthService(db_session)

# Refresh session before each request to avoid stale sessions
@app.before_request
def refresh_db_session():
    """Refresh database session before each request"""
    global db_session, auth_service
    try:
        # Test if session is still valid
        db_session.execute('SELECT 1').fetchone()
    except:
        # Session is stale, create new one
        db_session.close()
        db_session = get_session()
        auth_service = AuthService(db_session)

# Configuration
UPLOAD_FOLDER = Path('data/uploads')
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB

# Theme configuration file
THEME_CONFIG_FILE = Path('config/theme.json')
THEME_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

# Default theme
DEFAULT_THEME = {
    "name": "ETL Studio Default",
    "colors": {
        "primary": "#2563eb",      # Blue
        "secondary": "#7c3aed",    # Purple
        "success": "#10b981",      # Green
        "warning": "#f59e0b",      # Orange
        "danger": "#ef4444",       # Red
        "background": "#ffffff",   # White
        "surface": "#f9fafb",      # Light gray
        "text": "#111827",         # Dark gray
        "text_secondary": "#6b7280"
    },
    "fonts": {
        "family": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif",
        "size_base": "14px",
        "size_heading": "24px"
    },
    "spacing": {
        "unit": "8px",
        "border_radius": "8px"
    },
    "mode": "light"
}

def load_theme():
    """Load current theme from config file"""
    if THEME_CONFIG_FILE.exists():
        with open(THEME_CONFIG_FILE, 'r') as f:
            return json.load(f)
    else:
        save_theme(DEFAULT_THEME)
        return DEFAULT_THEME

def save_theme(theme):
    """Save theme to config file"""
    with open(THEME_CONFIG_FILE, 'w') as f:
        json.dump(theme, f, indent=2)

# ============================================================================
# ROUTES: Platform Pages
# ============================================================================

@app.route('/')
@login_required
def platform_home():
    """Platform homepage - App Marketplace"""
    theme = load_theme()
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    # Get tenant info
    tenant = None
    if user.tenant_id:
        from backend.models import Tenant
        tenant = db_session.query(Tenant).get(user.tenant_id)
    
    return render_template('platform_home.html', theme=theme, user=user, tenant=tenant)

@app.route('/settings')
@login_required
@role_required('platform_owner', 'workspace_admin')
def settings():
    """Platform settings page (admin only)"""
    theme = load_theme()
    return render_template('settings.html', theme=theme)

# ============================================================================
# ROUTES: App Instances
# ============================================================================

@app.route('/apps/<app_name>')
@login_required
def launch_app(app_name):
    """Launch app instance for current tenant"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    # For now, redirect to app-specific routes
    if app_name == 'etl-studio':
        return redirect('/app/etl-studio/dashboard')
    elif app_name == 'testing-app':
        return redirect('/app/testing-app/')  # Proxy to port 3000
    else:
        return jsonify({"error": "App not found"}), 404

@app.route('/app/testing-app')
@app.route('/app/testing-app/')
@app.route('/app/testing-app/<path:subpath>')
@login_required
def testing_app_proxy(subpath=''):
    """Proxy to TestScenarioApp on port 3000 (auto-start if not running)"""
    import requests
    import subprocess
    import time
    from flask import Response, request as flask_request
    
    # Build target URL
    target_url = f'http://localhost:3000/{subpath}'
    
    # Forward query parameters
    if flask_request.query_string:
        target_url += f'?{flask_request.query_string.decode()}'
    
    try:
        # Try to connect to port 3000
        if flask_request.method == 'GET':
            resp = requests.get(target_url, headers=dict(flask_request.headers), allow_redirects=False, timeout=2)
        elif flask_request.method == 'POST':
            resp = requests.post(target_url, 
                               data=flask_request.get_data(),
                               headers=dict(flask_request.headers),
                               allow_redirects=False,
                               timeout=2)
        else:
            resp = requests.request(
                method=flask_request.method,
                url=target_url,
                data=flask_request.get_data(),
                headers=dict(flask_request.headers),
                allow_redirects=False,
                timeout=2
            )
        
        # Return response from port 3000
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [(name, value) for (name, value) in resp.raw.headers.items()
                   if name.lower() not in excluded_headers]
        
        return Response(resp.content, resp.status_code, headers)
    
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
        # App not running - try to start it
        try:
            print("🚀 S4MTestScenarioApp not detected, starting it...")
            
            # Start the dev-start.ps1 script
            subprocess.Popen(
                ['powershell.exe', '-ExecutionPolicy', 'Bypass', '-File', r'C:\S4MTestScenarioApp\scripts\dev-start.ps1'],
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            
            # Show loading page that will auto-retry
            return f"""
            <html>
            <head>
                <title>Starting Testing App...</title>
                <meta http-equiv="refresh" content="5">
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                        background: #f8fafc;
                        padding: 48px;
                        text-align: center;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        background: white;
                        padding: 48px;
                        border-radius: 12px;
                        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
                    }}
                    h1 {{ color: #0f172a; margin-bottom: 16px; }}
                    .spinner {{
                        border: 4px solid #e2e8f0;
                        border-top: 4px solid #2563eb;
                        border-radius: 50%;
                        width: 48px;
                        height: 48px;
                        animation: spin 1s linear infinite;
                        margin: 32px auto;
                    }}
                    @keyframes spin {{
                        0% {{ transform: rotate(0deg); }}
                        100% {{ transform: rotate(360deg); }}
                    }}
                    .status {{ color: #64748b; margin: 16px 0; }}
                    .btn {{
                        display: inline-block;
                        padding: 12px 24px;
                        background: #64748b;
                        color: white;
                        text-decoration: none;
                        border-radius: 8px;
                        margin-top: 24px;
                        font-weight: 600;
                    }}
                    .btn:hover {{ background: #475569; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>🧪 Starting S4M Testing App</h1>
                    <div class="spinner"></div>
                    <p class="status">Starting backend and frontend servers...</p>
                    <p class="status">This page will refresh automatically in 5 seconds</p>
                    <small style="color: #94a3b8;">Backend: port 8000 | Frontend: port 3000</small>
                    <br>
                    <a href="/" class="btn">← Back to Platform</a>
                </div>
            </body>
            </html>
            """, 503
            
        except Exception as e:
            print(f"❌ Failed to start S4MTestScenarioApp: {e}")
            return f"""
            <html>
            <head>
                <title>Testing App - Start Failed</title>
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                        background: #f8fafc;
                        padding: 48px;
                        text-align: center;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        background: white;
                        padding: 48px;
                        border-radius: 12px;
                        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
                    }}
                    h1 {{ color: #0f172a; margin-bottom: 16px; }}
                    .error {{ color: #ef4444; font-size: 18px; margin-bottom: 24px; }}
                    pre {{
                        background: #1e293b;
                        color: #e2e8f0;
                        padding: 20px;
                        border-radius: 8px;
                        text-align: left;
                        overflow-x: auto;
                        margin: 24px 0;
                    }}
                    .btn {{
                        display: inline-block;
                        padding: 12px 24px;
                        background: #2563eb;
                        color: white;
                        text-decoration: none;
                        border-radius: 8px;
                        margin: 8px;
                        font-weight: 600;
                    }}
                    .btn:hover {{ background: #1e40af; }}
                    .btn-secondary {{
                        background: #64748b;
                    }}
                    .btn-secondary:hover {{ background: #475569; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>🧪 S4M Testing App</h1>
                    <p class="error">❌ Failed to auto-start: {str(e)}</p>
                    <p>Please start it manually:</p>
                    <pre>cd C:\\S4MTestScenarioApp
.\\scripts\\dev-start.ps1</pre>
                    <p><small>This will start both backend (port 8000) and frontend (port 3000)</small></p>
                    <div style="margin-top: 32px;">
                        <a href="/" class="btn btn-secondary">← Back to Platform</a>
                        <a href="/app/testing-app/" class="btn">🔄 Retry Connection</a>
                    </div>
                </div>
            </body>
            </html>
            """, 503

# ============================================================================
# ROUTES: Theme Management (Database-backed with inheritance)
# ============================================================================

from backend.theme_service import ThemeService
theme_service = ThemeService()

@app.route('/api/theme', methods=['GET'])
@login_required
def get_theme_api():
    """Get theme for current user with inheritance"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    # Get query params
    app_name = request.args.get('app')
    
    # Resolve theme with inheritance
    theme = theme_service.get_theme(
        tenant_id=str(user.tenant_id) if user.tenant_id else None,
        app_name=app_name
    )
    
    return jsonify(theme)

@app.route('/api/theme/platform', methods=['POST'])
@login_required
def update_platform_theme():
    """Update platform-wide theme (Platform Owner only)"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    try:
        theme_data = request.json
        platform_theme = theme_service.save_platform_theme(user, theme_data)
        return jsonify({
            "message": "Platform theme updated",
            "theme": platform_theme
        })
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/theme/tenant', methods=['POST'])
@login_required
def update_tenant_theme():
    """Update tenant theme (Customer Owner or higher)"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    try:
        theme_data = request.json
        tenant_id = theme_data.get('tenant_id', str(user.tenant_id))
        
        # Remove tenant_id from theme_data to avoid passing it to save function
        if 'tenant_id' in theme_data:
            del theme_data['tenant_id']
        
        tenant_theme = theme_service.save_tenant_theme(user, tenant_id, theme_data)
        return jsonify({
            "message": "Tenant theme updated",
            "theme": tenant_theme
        })
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except Exception as e:
        import traceback
        traceback.print_exc()  # Print full error to console
        return jsonify({"error": str(e)}), 500

@app.route('/api/theme/app', methods=['POST'])
@login_required
def update_app_theme():
    """Update app-specific theme (Customer Owner or higher)"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    try:
        theme_data = request.json
        tenant_id = theme_data.get('tenant_id', str(user.tenant_id))
        app_name = theme_data.get('app_name')
        
        if not app_name:
            return jsonify({"error": "app_name required"}), 400
        
        # Remove metadata from theme_data
        if 'tenant_id' in theme_data:
            del theme_data['tenant_id']
        if 'app_name' in theme_data:
            del theme_data['app_name']
        
        app_theme = theme_service.save_app_theme(user, tenant_id, app_name, theme_data)
        return jsonify({
            "message": f"Theme updated for {app_name}",
            "theme": app_theme
        })
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except Exception as e:
        import traceback
        traceback.print_exc()  # Print full error to console
        return jsonify({"error": str(e)}), 500

@app.route('/api/theme/presets', methods=['GET'])
def get_theme_presets():
    """Get available theme presets"""
    return jsonify(theme_service.get_theme_presets())

@app.route('/api/theme/logo', methods=['POST'])
@login_required
def upload_logo():
    """Upload logo for platform/tenant/app"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    # Validate file type
    allowed_extensions = {'png', 'svg', 'jpg', 'jpeg'}
    file_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    if file_ext not in allowed_extensions:
        return jsonify({"error": f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"}), 400
    
    # Validate file size (5MB max)
    file.seek(0, 2)  # Seek to end
    file_size = file.tell()
    file.seek(0)  # Reset
    
    max_size = 5 * 1024 * 1024  # 5MB
    if file_size > max_size:
        size_mb = file_size / (1024 * 1024)
        return jsonify({"error": f"File too large ({size_mb:.1f}MB). Maximum: 5MB"}), 400
    
    # Determine storage path based on level
    level = request.form.get('level', 'tenant')  # platform, tenant, or app
    
    if level == 'platform':
        if user.role != 'platform_owner':
            return jsonify({"error": "Only Platform Owner can upload platform logo"}), 403
        logo_dir = Path('data/logos/platform')
    else:
        if not user.tenant_id:
            return jsonify({"error": "User must belong to a tenant"}), 400
        logo_dir = Path(f'data/logos/{user.tenant_id}')
    
    logo_dir.mkdir(parents=True, exist_ok=True)
    
    # Save file
    filename = secure_filename(f"logo.{file_ext}")
    filepath = logo_dir / filename
    file.save(str(filepath))
    
    # Return relative path
    logo_path = str(filepath).replace('\\', '/')
    
    return jsonify({
        "message": "Logo uploaded successfully",
        "logo_path": logo_path
    })

@app.route('/settings/theme')
@login_required
def theme_settings():
    """Theme settings page (role-restricted)"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    # Check permissions
    allowed_roles = ['platform_owner', 'reseller_admin', 'customer_owner']
    if user.role not in allowed_roles:
        return "Access denied. Only administrators can modify themes.", 403
    
    # Get current theme
    theme = theme_service.get_theme(
        tenant_id=str(user.tenant_id) if user.tenant_id else None
    )
    
    # Get tenant info
    tenant = None
    if user.tenant_id:
        from backend.models import Tenant
        tenant = db_session.query(Tenant).get(user.tenant_id)
    
    return render_template('settings/theme.html', 
                          user=user.to_dict(),
                          tenant=tenant.to_dict() if tenant else None,
                          theme=theme,
                          presets=theme_service.get_theme_presets())

# ============================================================================
# ROUTES: Authentication
# ============================================================================

@app.route('/login')
def login_page():
    """Show login page"""
    if 'user_id' in session:
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Authenticate user"""
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400
    
    # Authenticate
    success, user, error = auth_service.login(email, password)
    
    if not success:
        return jsonify({"error": error}), 401
    
    # Create session
    session.permanent = True
    session['user_id'] = user.id
    session['user_email'] = user.email
    session['user_role'] = user.role
    session['tenant_id'] = user.tenant_id
    session['user_name'] = f"{user.first_name} {user.last_name}"
    
    return jsonify({
        "success": True,
        "user": user.to_dict()
    })

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """Log user out"""
    user_id = session.get('user_id')
    if user_id:
        auth_service.logout(user_id)
    
    session.clear()
    return jsonify({"success": True})

@app.route('/api/auth/me', methods=['GET'])
@login_required
def get_current_user():
    """Get current user info"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    if not user:
        session.clear()
        return jsonify({"error": "User not found"}), 404
    
    return jsonify(user.to_dict())

# ============================================================================
# ROUTES: Data Management
# ============================================================================

@app.route('/api/projects', methods=['GET'])
@login_required
def list_projects():
    """List all ETL projects (filtered by tenant)"""
    tenant_id = session.get('tenant_id')
    projects_dir = Path('data/projects')
    projects = []
    
    for project_path in projects_dir.iterdir():
        if project_path.is_dir():
            db = ProjectDatabase(project_path)
            tables = db.list_tables()
            db.close()
            
            projects.append({
                "name": project_path.name,
                "path": str(project_path),
                "tables": tables,
                "table_count": len(tables)
            })
    
    return jsonify(projects)

@app.route('/api/upload', methods=['POST'])
@login_required
@permission_required('upload_data')
def upload_file():
    """
    Upload Excel/CSV file and analyze schema
    Requires: upload_data permission
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    project_name = request.form.get('project', 'default')
    tenant_id = session.get('tenant_id')  # Filter by tenant
    
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400
    
    # Save file
    filename = secure_filename(file.filename)
    filepath = app.config['UPLOAD_FOLDER'] / filename
    file.save(filepath)
    
    # Analyze schema
    detector = SchemaDetector()
    analysis = detector.analyze_file(filepath)
    
    # Create database and table
    project_dir = Path(f'data/projects/{project_name}')
    db = ProjectDatabase(project_dir)
    db.create_table_from_schema(analysis['schema'])
    
    # Insert data
    import pandas as pd
    df = pd.read_excel(filepath) if filepath.suffix != '.csv' else pd.read_csv(filepath)
    db.insert_dataframe(df, analysis['schema']['table_name'])
    db.close()
    
    return jsonify({
        "message": "File uploaded and analyzed",
        "analysis": analysis,
        "project": project_name
    })

@app.route('/api/projects/<project_name>/tables', methods=['GET'])
def get_project_tables(project_name):
    """Get all tables in a project"""
    project_dir = Path(f'data/projects/{project_name}')
    db = ProjectDatabase(project_dir)
    
    tables = []
    for table_name in db.list_tables():
        info = db.get_table_info(table_name)
        tables.append(info)
    
    db.close()
    return jsonify(tables)

@app.route('/api/projects/<project_name>/tables/<table_name>/data', methods=['GET'])
def get_table_data(project_name, table_name):
    """Get data from a table"""
    limit = request.args.get('limit', 100, type=int)
    offset = request.args.get('offset', 0, type=int)
    
    project_dir = Path(f'data/projects/{project_name}')
    db = ProjectDatabase(project_dir)
    
    # Get data
    data = db.query(f"SELECT * FROM {table_name} LIMIT ? OFFSET ?", (limit, offset))
    
    # Get total count
    total = db.query(f"SELECT COUNT(*) as count FROM {table_name}")[0]['count']
    
    db.close()
    
    return jsonify({
        "data": data,
        "total": total,
        "limit": limit,
        "offset": offset
    })

# ============================================================================
# ROUTES: ETL Operations
# ============================================================================

from backend.etl.excel_analyzer import ExcelAnalyzer
from backend.models import Project, ETLFile, ETLJob
import json

etl_analyzer = ExcelAnalyzer()

@app.route('/etl')
@login_required
def etl_dashboard():
    """ETL Studio main dashboard"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    # Get user's projects
    if user.tenant_id:
        projects = db_session.query(Project).filter_by(
            tenant_id=user.tenant_id,
            is_active=True
        ).all()
    else:
        # Platform owner sees all projects
        projects = db_session.query(Project).filter_by(is_active=True).all()
    
    # Get project stats
    projects_with_stats = []
    for project in projects:
        files_count = db_session.query(ETLFile).filter_by(project_id=project.id).count()
        jobs_count = db_session.query(ETLJob).filter_by(project_id=project.id).count()
        
        # Get total records from completed jobs
        total_records = db_session.query(ETLJob).filter_by(
            project_id=project.id,
            status='completed'
        ).with_entities(ETLJob.records_processed).all()
        
        records_sum = sum([int(r[0]) for r in total_records if r[0]]) if total_records else 0
        
        project_dict = project.to_dict()
        project_dict['stats'] = {
            'files': files_count,
            'jobs': jobs_count,
            'records': records_sum
        }
        projects_with_stats.append(project_dict)
    
    # Get recent activities
    recent_files = db_session.query(ETLFile).join(Project).filter(
        Project.tenant_id == user.tenant_id if user.tenant_id else True
    ).order_by(ETLFile.uploaded_at.desc()).limit(5).all()
    
    activities = []
    for file in recent_files:
        activities.append({
            'icon': '📤',
            'type': 'upload',
            'title': f'{file.original_filename} uploaded',
            'detail': f'{file.project.name} • {file.uploaded_at.strftime("%Y-%m-%d %H:%M") if file.uploaded_at else "Unknown"}'
        })
    
    # Get overall stats
    if user.tenant_id:
        total_files = db_session.query(ETLFile).join(Project).filter(
            Project.tenant_id == user.tenant_id
        ).count()
        
        completed_jobs = db_session.query(ETLJob).join(Project).filter(
            Project.tenant_id == user.tenant_id,
            ETLJob.status == 'completed'
        ).count()
        
        total_jobs = db_session.query(ETLJob).join(Project).filter(
            Project.tenant_id == user.tenant_id
        ).count()
        
        all_records = db_session.query(ETLJob).join(Project).filter(
            Project.tenant_id == user.tenant_id,
            ETLJob.status == 'completed'
        ).with_entities(ETLJob.records_processed).all()
    else:
        total_files = db_session.query(ETLFile).count()
        completed_jobs = db_session.query(ETLJob).filter_by(status='completed').count()
        total_jobs = db_session.query(ETLJob).count()
        all_records = db_session.query(ETLJob).filter_by(status='completed').with_entities(ETLJob.records_processed).all()
    
    total_records = sum([int(r[0]) for r in all_records if r[0]]) if all_records else 0
    success_rate = int((completed_jobs / total_jobs * 100)) if total_jobs > 0 else 0
    
    stats = {
        'total_records': total_records,
        'total_files': total_files,
        'completed_jobs': completed_jobs,
        'success_rate': success_rate
    }
    
    # Get theme
    theme = theme_service.get_theme(
        tenant_id=str(user.tenant_id) if user.tenant_id else None,
        app_name='etl_studio'
    )
    
    return render_template('etl/dashboard.html',
                          user=user.to_dict(),
                          projects=projects_with_stats,
                          activities=activities,
                          stats=stats,
                          theme=theme,
                          session=session)

@app.route('/etl/project/<project_id>')
@login_required
def etl_project(project_id):
    """ETL project detail page"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    # Convert project_id to UUID
    try:
        project_uuid = uuid.UUID(project_id)
    except ValueError:
        return "Invalid project ID", 400
    
    # Get project
    project = db_session.query(Project).filter_by(id=project_uuid).first()
    if not project:
        return "Project not found", 404
    
    # Check access
    if user.tenant_id and project.tenant_id != user.tenant_id:
        return "Access denied", 403
    
    # Get project files
    files = db_session.query(ETLFile).filter_by(project_id=project_uuid).order_by(
        ETLFile.uploaded_at.desc()
    ).limit(10).all()
    
    files_list = []
    for file in files:
        file_dict = file.to_dict()
        file_dict['uploaded_at'] = file.uploaded_at.strftime("%Y-%m-%d %H:%M")
        files_list.append(file_dict)
    
    # Get theme
    theme = theme_service.get_theme(
        tenant_id=str(user.tenant_id) if user.tenant_id else None,
        app_name='etl_studio'
    )
    
    return render_template('etl/project.html',
                          user=user.to_dict(),
                          project=project.to_dict(),
                          files=files_list,
                          theme=theme,
                          session=session)

@app.route('/api/etl/projects', methods=['POST'])
@login_required
def create_etl_project():
    """Create new ETL project"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    data = request.json
    name = data.get('name')
    description = data.get('description', '')
    
    if not name:
        return jsonify({"error": "Project name required"}), 400
    
    # Create project
    project = Project(
        tenant_id=user.tenant_id,
        name=name,
        description=description,
        created_by=user.id
    )
    
    db_session.add(project)
    db_session.commit()
    
    return jsonify(project.to_dict())

@app.route('/etl/upload')
@login_required
def etl_upload_page():
    """ETL upload page - DEPRECATED, redirect to dashboard"""
    return redirect('/etl')

@app.route('/api/etl/upload', methods=['POST'])
@login_required
def upload_etl_file():
    """Upload and analyze Excel/CSV file"""
    user_id = session['user_id']
    user = db_session.query(User).get(user_id)
    
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    project_id = request.form.get('project_id')
    
    if not project_id:
        return jsonify({"error": "Project ID required"}), 400
    
    # Convert project_id to UUID
    try:
        project_uuid = uuid.UUID(project_id)
    except ValueError:
        return jsonify({"error": "Invalid project ID"}), 400
    
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    # Validate file type
    allowed_extensions = {'xlsx', 'xls', 'csv'}
    file_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    if file_ext not in allowed_extensions:
        return jsonify({"error": f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"}), 400
    
    try:
        # Save file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        
        # Create project upload folder
        project_upload_dir = UPLOAD_FOLDER / str(project_uuid)
        project_upload_dir.mkdir(parents=True, exist_ok=True)
        
        filepath = project_upload_dir / unique_filename
        file.save(filepath)
        
        # Get file size
        file_size = filepath.stat().st_size
        
        # Analyze file
        analysis = etl_analyzer.analyze(filepath)
        
        # Count rows and sheets
        row_count = sum([analysis['details'][sheet]['row_count'] for sheet in analysis['sheets']])
        sheet_count = len(analysis['sheets'])
        
        # Save to database
        etl_file = ETLFile(
            project_id=project_uuid,
            uploaded_by=user.id,
            filename=unique_filename,
            original_filename=filename,
            file_path=str(filepath),
            file_size=file_size,
            file_type=file_ext,
            sheet_count=sheet_count,
            row_count=row_count,
            analysis_json=json.dumps(analysis),
            status='analyzed'
        )
        
        db_session.add(etl_file)
        db_session.commit()
        
        return jsonify({
            "message": "File uploaded and analyzed successfully",
            "file_id": str(etl_file.id),
            "filename": unique_filename,
            "analysis": analysis
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# ============================================================================
# STATIC FILES
# ============================================================================

@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve static files"""
    return send_from_directory('frontend/static', filename)

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 ETL STUDIO - Starting Server")
    print("=" * 60)
    print(f"📂 Upload folder: {UPLOAD_FOLDER}")
    print(f"🎨 Theme config: {THEME_CONFIG_FILE}")
    print(f"🔐 Auth database initialized")
    
    # Create default platform owner if doesn't exist
    auth_service.create_default_users()
    print(f"👤 Default user: erwin.schmidt@invest-it.nl / ChangeMeNow123!")
    
    print(f"🌐 Server: http://localhost:5001")
    print(f"🔐 Login: http://localhost:5001/login")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5001)
