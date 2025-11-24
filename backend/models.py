"""
Authentication & RBAC Database Models
SQLAlchemy ORM for multi-tenant architecture
"""

from datetime import datetime
import uuid
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import create_engine, Column, String, Boolean, DateTime, ForeignKey, Text, DECIMAL
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy.dialects.postgresql import UUID

Base = declarative_base()

class Reseller(Base):
    __tablename__ = 'resellers'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    contact_email = Column(String(255))
    commission_rate = Column(DECIMAL(5, 2))
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    tenants = relationship("Tenant", back_populates="reseller")
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
            "contact_email": self.contact_email,
            "commission_rate": float(self.commission_rate) if self.commission_rate else None,
            "created_at": self.created_at.isoformat(),
            "is_active": self.is_active
        }


class Tenant(Base):
    __tablename__ = 'tenants'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reseller_id = Column(UUID(as_uuid=True), ForeignKey('resellers.id'), nullable=True)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False)  # URL-safe: s4m, tata
    subdomain = Column(String(50), unique=True, nullable=True)
    domain = Column(String(255), unique=True, nullable=True)  # Custom domain
    logo_path = Column(String(500))
    theme_json = Column(Text)
    subscription_tier = Column(String(50), default='free')  # free, pro, enterprise
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    reseller = relationship("Reseller", back_populates="tenants")
    users = relationship("User", back_populates="tenant")
    projects = relationship("Project", back_populates="tenant")
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
            "slug": self.slug,
            "subdomain": self.subdomain,
            "domain": self.domain,
            "logo_path": self.logo_path,
            "subscription_tier": self.subscription_tier,
            "created_at": self.created_at.isoformat(),
            "is_active": self.is_active
        }


class User(Base):
    __tablename__ = 'users'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id'), nullable=True)  # Nullable for platform_owner
    reseller_id = Column(UUID(as_uuid=True), ForeignKey('resellers.id'), nullable=True)  # For reseller_admin
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)  # See ROLES constant below
    first_name = Column(String(100))
    last_name = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="users")
    reseller = relationship("Reseller")
    created_projects = relationship("Project", back_populates="creator")
    
    def set_password(self, password):
        """Hash password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    @property
    def full_name(self):
        """Get full name"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.email
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "email": self.email,
            "role": self.role,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "full_name": self.full_name,
            "tenant_id": str(self.tenant_id) if self.tenant_id else None,
            "created_at": self.created_at.isoformat(),
            "last_login": self.last_login.isoformat() if self.last_login else None,
            "is_active": self.is_active
        }


class Project(Base):
    __tablename__ = 'projects'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id'), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    theme_json = Column(Text)  # Optional project-specific theme
    created_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="projects")
    creator = relationship("User", back_populates="created_projects")
    members = relationship("ProjectMember", back_populates="project")
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "tenant_id": str(self.tenant_id),
            "created_by": str(self.created_by),
            "created_at": self.created_at.isoformat(),
            "is_active": self.is_active
        }


class ProjectMember(Base):
    __tablename__ = 'project_members'
    
    project_id = Column(UUID(as_uuid=True), ForeignKey('projects.id'), primary_key=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), primary_key=True)
    role = Column(String(50), nullable=False)  # Override workspace role for this project
    expires_at = Column(DateTime, nullable=True)
    added_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="members")
    user = relationship("User")


class AuditLog(Base):
    __tablename__ = 'audit_log'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id'))
    action = Column(String(100), nullable=False)
    resource_type = Column(String(50))
    resource_id = Column(String(255))
    old_value = Column(Text)
    new_value = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    ip_address = Column(String(50))
    
    # Relationships
    user = relationship("User")


class ETLFile(Base):
    """Uploaded files for ETL processing"""
    __tablename__ = 'etl_files'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey('projects.id'), nullable=False)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(DECIMAL(15, 2))  # In bytes
    file_type = Column(String(50))  # xlsx, xls, csv
    sheet_count = Column(DECIMAL(10, 0))
    row_count = Column(DECIMAL(15, 0))
    analysis_json = Column(Text)  # Full analysis data
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50), default='uploaded')  # uploaded, analyzed, processing, completed, failed
    
    # Relationships
    project = relationship("Project")
    uploader = relationship("User")
    jobs = relationship("ETLJob", back_populates="source_file")
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "project_id": str(self.project_id),
            "filename": self.filename,
            "original_filename": self.original_filename,
            "file_size": float(self.file_size) if self.file_size else None,
            "file_type": self.file_type,
            "sheet_count": int(self.sheet_count) if self.sheet_count else None,
            "row_count": int(self.row_count) if self.row_count else None,
            "uploaded_at": self.uploaded_at.isoformat(),
            "status": self.status
        }


class ETLTemplate(Base):
    """Mapping templates for transformations"""
    __tablename__ = 'etl_templates'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey('projects.id'), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    template_json = Column(Text, nullable=False)  # Full template configuration
    created_by = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    project = relationship("Project")
    creator = relationship("User")
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "project_id": str(self.project_id),
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


class ETLJob(Base):
    """ETL execution jobs"""
    __tablename__ = 'etl_jobs'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey('projects.id'), nullable=False)
    source_file_id = Column(UUID(as_uuid=True), ForeignKey('etl_files.id'), nullable=False)
    template_id = Column(UUID(as_uuid=True), ForeignKey('etl_templates.id'), nullable=True)
    name = Column(String(255), nullable=False)
    status = Column(String(50), default='pending')  # pending, running, completed, failed
    started_by = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    records_processed = Column(DECIMAL(15, 0))
    records_success = Column(DECIMAL(15, 0))
    records_failed = Column(DECIMAL(15, 0))
    output_file_path = Column(String(500))
    error_log = Column(Text)
    execution_time = Column(DECIMAL(10, 2))  # In seconds
    
    # Relationships
    project = relationship("Project")
    source_file = relationship("ETLFile", back_populates="jobs")
    template = relationship("ETLTemplate")
    executor = relationship("User")
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "project_id": str(self.project_id),
            "name": self.name,
            "status": self.status,
            "started_at": self.started_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "records_processed": int(self.records_processed) if self.records_processed else None,
            "records_success": int(self.records_success) if self.records_success else None,
            "records_failed": int(self.records_failed) if self.records_failed else None,
            "execution_time": float(self.execution_time) if self.execution_time else None
        }


class PlatformTheme(Base):
    __tablename__ = 'platform_themes'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=False)  # Only one can be active
    colors_json = Column(Text, nullable=False)  # JSON: {primary, secondary, success, ...}
    fonts_json = Column(Text, nullable=False)   # JSON: {family, size_base, size_heading}
    spacing_json = Column(Text, nullable=False) # JSON: {unit, border_radius}
    logo_path = Column(String(500))
    created_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    creator = relationship("User")
    
    def to_dict(self):
        import json
        return {
            "id": str(self.id),
            "name": self.name,
            "is_active": self.is_active,
            "colors": json.loads(self.colors_json),
            "fonts": json.loads(self.fonts_json),
            "spacing": json.loads(self.spacing_json),
            "logo_path": self.logo_path,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


class TenantTheme(Base):
    __tablename__ = 'tenant_themes'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id'), nullable=False, unique=True)
    colors_json = Column(Text)  # Nullable - inherits from platform if null
    fonts_json = Column(Text)
    spacing_json = Column(Text)
    logo_path = Column(String(500))
    created_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tenant = relationship("Tenant")
    creator = relationship("User")
    
    def to_dict(self):
        import json
        result = {
            "id": str(self.id),
            "tenant_id": str(self.tenant_id),
            "logo_path": self.logo_path,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
        if self.colors_json:
            result["colors"] = json.loads(self.colors_json)
        if self.fonts_json:
            result["fonts"] = json.loads(self.fonts_json)
        if self.spacing_json:
            result["spacing"] = json.loads(self.spacing_json)
        return result


class AppTheme(Base):
    __tablename__ = 'app_themes'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey('tenants.id'), nullable=False)
    app_name = Column(String(100), nullable=False)  # etl-studio, testing-app, crm-studio, etc.
    colors_json = Column(Text)
    fonts_json = Column(Text)
    spacing_json = Column(Text)
    logo_path = Column(String(500))
    created_by = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tenant = relationship("Tenant")
    creator = relationship("User")
    
    def to_dict(self):
        import json
        result = {
            "id": str(self.id),
            "tenant_id": str(self.tenant_id),
            "app_name": self.app_name,
            "logo_path": self.logo_path,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
        if self.colors_json:
            result["colors"] = json.loads(self.colors_json)
        if self.fonts_json:
            result["fonts"] = json.loads(self.fonts_json)
        if self.spacing_json:
            result["spacing"] = json.loads(self.spacing_json)
        return result


# Role Constants
ROLES = {
    # Platform Level
    'platform_owner': {
        'level': 1,
        'name': 'Platform Owner',
        'description': 'Full system access'
    },
    'reseller_admin': {
        'level': 2,
        'name': 'Reseller Admin',
        'description': 'Manage customers for reseller'
    },
    'customer_owner': {
        'level': 3,
        'name': 'Customer Owner',
        'description': 'Business owner of tenant'
    },
    
    # Workspace Level
    'workspace_admin': {
        'level': 4,
        'name': 'Workspace Admin',
        'description': 'Full technical control within tenant'
    },
    'etl_designer': {
        'level': 5,
        'name': 'ETL Designer',
        'description': 'Design and build pipelines'
    },
    'operator': {
        'level': 6,
        'name': 'Operator',
        'description': 'Execute and monitor jobs'
    },
    'data_steward': {
        'level': 7,
        'name': 'Data Steward',
        'description': 'Validate data quality'
    },
    'contributor': {
        'level': 8,
        'name': 'Contributor',
        'description': 'Limited technical access'
    },
    'viewer': {
        'level': 9,
        'name': 'Viewer',
        'description': 'Read-only access'
    }
}


# Database initialization
DB_URL = 'sqlite:///data/etl_studio.db'
engine = None
Session = None

def init_db(db_url=None):
    """Initialize database and create tables"""
    global engine, Session
    
    if db_url is None:
        db_url = DB_URL
    
    # Ensure data directory exists
    import os
    os.makedirs('data', exist_ok=True)
    
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return engine


def get_session():
    """Get database session"""
    global Session
    if Session is None:
        init_db()
    return Session()
