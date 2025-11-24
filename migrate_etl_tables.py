"""
Add ETL tables to database
"""

from backend.models import Base, init_db, get_session

def migrate():
    """Create ETL tables"""
    print("Creating ETL tables...")
    
    # Initialize database (creates all tables from Base)
    engine = init_db()
    
    # Create all tables
    Base.metadata.create_all(engine)
    
    print("✅ ETL tables created successfully!")
    print("   - etl_files")
    print("   - etl_templates")
    print("   - etl_jobs")

if __name__ == '__main__':
    migrate()
