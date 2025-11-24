"""
Initialize Database and Create Platform Owner
Run once during setup
"""

from backend.models import init_db, get_session
from backend.auth_service import AuthService

def setup():
    """Initialize database and create default users"""
    print("Initializing database...")
    init_db()
    
    print("Creating default platform owner...")
    db_session = get_session()
    auth_service = AuthService(db_session)
    
    user = auth_service.create_default_users()
    
    if user:
        print("SUCCESS: Database initialized!")
        print(f"   Email: {user.email}")
        print(f"   Role: {user.role}")
        print(f"   Default password: ChangeMeNow123!")
        print("")
        print("IMPORTANT: Change password after first login!")
    else:
        print("INFO: Platform owner already exists")
    
    db_session.close()

if __name__ == '__main__':
    setup()
