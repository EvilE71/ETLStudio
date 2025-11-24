"""
Create S4M Tenant and Test User
"""

from backend.models import get_session, Tenant, User
import uuid

def create_s4m_tenant():
    """Create S4M tenant and user"""
    db = get_session()
    
    # Check if S4M tenant exists
    existing_tenant = db.query(Tenant).filter_by(slug='s4m').first()
    if existing_tenant:
        print("S4M tenant already exists")
        return existing_tenant
    
    # Create S4M tenant
    tenant = Tenant(
        name='S4M',
        slug='s4m',
        domain='s4m.mypersonaldeveloper.com',
        is_active=True
    )
    db.add(tenant)
    db.commit()
    print(f"Created tenant: {tenant.name} (ID: {tenant.id})")
    
    # Create S4M workspace admin user
    user = User(
        email='admin@s4m.nl',
        role='workspace_admin',
        first_name='S4M',
        last_name='Admin',
        tenant_id=tenant.id,
        is_active=True
    )
    user.set_password('S4M2025!')
    db.add(user)
    db.commit()
    
    print(f"Created user: {user.email}")
    print(f"Password: S4M2025!")
    print(f"Role: {user.role}")
    
    db.close()
    return tenant

if __name__ == '__main__':
    create_s4m_tenant()
