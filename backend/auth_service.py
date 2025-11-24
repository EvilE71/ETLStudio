"""
Authentication Service
Handles login, logout, session management, permissions
"""

from functools import wraps
from flask import session, redirect, url_for, request, jsonify
from datetime import datetime
from backend.models import User, Tenant, AuditLog, get_session, ROLES


class AuthService:
    """Centralized authentication and authorization"""
    
    def __init__(self, db_session):
        self.db = db_session
    
    def login(self, email, password):
        """
        Authenticate user
        Returns: (success: bool, user: User|None, error: str|None)
        """
        user = self.db.query(User).filter_by(email=email, is_active=True).first()
        
        if not user:
            return False, None, "User not found"
        
        if not user.check_password(password):
            return False, None, "Invalid password"
        
        # Update last login
        user.last_login = datetime.utcnow()
        self.db.commit()
        
        # Log activity
        self.log_activity(
            user_id=user.id,
            tenant_id=user.tenant_id,
            action='login',
            ip_address=request.remote_addr if request else None
        )
        
        return True, user, None
    
    def logout(self, user_id):
        """Log user out"""
        self.log_activity(
            user_id=user_id,
            action='logout',
            ip_address=request.remote_addr if request else None
        )
    
    def can(self, user, action, resource_type=None):
        """
        Check if user can perform action
        
        Args:
            user: User object
            action: str (e.g., 'create_pipeline', 'delete_connection')
            resource_type: str (e.g., 'pipeline', 'connection')
        
        Returns: bool
        """
        # Platform owner can do everything
        if user.role == 'platform_owner':
            return True
        
        # Get permissions for role
        permissions = self._get_role_permissions(user.role)
        
        # Check permission
        permission_key = f"{action}_{resource_type}" if resource_type else action
        return permission_key in permissions
    
    def _get_role_permissions(self, role):
        """
        Get list of permissions for role
        Returns set of permission strings
        """
        permissions = {
            'platform_owner': {'*'},  # All permissions
            
            'reseller_admin': {
                'create_tenant', 'delete_tenant', 'view_tenant',
                'view_analytics', 'manage_billing'
            },
            
            'customer_owner': {
                'delete_tenant', 'view_tenant', 'manage_billing',
                'manage_workspace_users'
            },
            
            'workspace_admin': {
                'manage_workspace_users', 'create_project', 'delete_project',
                'create_connection', 'edit_connection', 'delete_connection', 'view_connection',
                'create_pipeline', 'edit_pipeline', 'delete_pipeline', 'view_pipeline',
                'create_transform', 'edit_transform', 'delete_transform',
                'write_python', 'write_sql', 'execute_script',
                'run_job', 'create_schedule', 'cancel_job',
                'view_logs', 'export_data', 'delete_data', 'upload_data'
            },
            
            'etl_designer': {
                'create_connection', 'edit_connection', 'view_connection',
                'create_pipeline', 'edit_pipeline', 'delete_pipeline', 'view_pipeline',
                'create_transform', 'edit_transform', 'delete_transform',
                'write_python', 'write_sql', 'execute_script_test',
                'view_logs', 'export_data', 'upload_data'
            },
            
            'operator': {
                'view_connection', 'view_pipeline',
                'run_job', 'create_schedule', 'edit_schedule', 'cancel_job', 'retry_job',
                'view_logs', 'export_data', 'upload_data'
            },
            
            'data_steward': {
                'view_pipeline', 'approve_transform',
                'review_quality', 'skip_fix_records',
                'view_logs', 'export_validation', 'upload_data'
            },
            
            'contributor': {
                'view_pipeline', 'write_sql_select',
                'view_logs', 'export_reports'
            },
            
            'viewer': {
                'view_pipeline', 'view_logs', 'view_reports'
            }
        }
        
        return permissions.get(role, set())
    
    def require_tenant_access(self, user, tenant_id):
        """
        Check if user has access to tenant
        
        Returns: (has_access: bool, error: str|None)
        """
        # Platform owner has access to all
        if user.role == 'platform_owner':
            return True, None
        
        # Reseller admin can access their tenants
        if user.role == 'reseller_admin' and user.reseller_id:
            tenant = self.db.query(Tenant).filter_by(id=tenant_id).first()
            if tenant and tenant.reseller_id == user.reseller_id:
                return True, None
            return False, "Not your customer"
        
        # Regular users must belong to tenant
        if user.tenant_id == tenant_id:
            return True, None
        
        return False, "Access denied to this tenant"
    
    def log_activity(self, user_id, action, tenant_id=None, resource_type=None, 
                     resource_id=None, old_value=None, new_value=None, ip_address=None):
        """Log user activity for audit trail"""
        log = AuditLog(
            user_id=user_id,
            tenant_id=tenant_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            old_value=old_value,
            new_value=new_value,
            ip_address=ip_address
        )
        self.db.add(log)
        self.db.commit()
    
    def create_default_users(self):
        """Create default platform owner (for initial setup)"""
        # Check if platform owner exists
        existing = self.db.query(User).filter_by(role='platform_owner').first()
        if existing:
            return existing
        
        # Create platform owner
        owner = User(
            email='erwin.schmidt@invest-it.nl',
            role='platform_owner',
            first_name='Erwin',
            last_name='Schmidt',
            is_active=True
        )
        owner.set_password('ChangeMeNow123!')  # MUST CHANGE ON FIRST LOGIN
        
        self.db.add(owner)
        self.db.commit()
        
        return owner


# Flask decorators for route protection
def login_required(f):
    """Require user to be logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            # Check if request is JSON API call
            if request.path.startswith('/api/'):
                return jsonify({"error": "Not authenticated"}), 401
            # Otherwise redirect to login page
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated_function


def role_required(*allowed_roles):
    """Require specific role(s)"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_role' not in session:
                if request.path.startswith('/api/'):
                    return jsonify({"error": "Not authenticated"}), 401
                return redirect(url_for('login_page'))
            
            if session['user_role'] not in allowed_roles:
                return jsonify({"error": f"Insufficient permissions. Required: {allowed_roles}"}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def permission_required(action, resource_type=None):
    """Require specific permission"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                if request.path.startswith('/api/'):
                    return jsonify({"error": "Not authenticated"}), 401
                return redirect(url_for('login_page'))
            
            # Get user and check permission
            db_session = get_session()
            user_id = session['user_id']
            user = db_session.query(User).get(user_id)
            
            if not user:
                session.clear()
                return jsonify({"error": "User not found"}), 401
            
            # Check permission
            auth_service = AuthService(db_session)
            if not auth_service.can(user, action, resource_type):
                return jsonify({"error": f"Missing permission: {action}"}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
