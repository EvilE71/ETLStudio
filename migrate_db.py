"""
Add slug and domain columns to existing database
"""

import sqlite3

def migrate():
    conn = sqlite3.connect('data/etl_studio.db')
    cursor = conn.cursor()
    
    # Check if slug column exists
    cursor.execute("PRAGMA table_info(tenants)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'slug' not in columns:
        print("Adding slug column...")
        cursor.execute("ALTER TABLE tenants ADD COLUMN slug VARCHAR(100)")
        cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_tenant_slug ON tenants(slug)")
        
    if 'domain' not in columns:
        print("Adding domain column...")
        cursor.execute("ALTER TABLE tenants ADD COLUMN domain VARCHAR(255)")
        cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_tenant_domain ON tenants(domain)")
    
    conn.commit()
    conn.close()
    print("Migration complete!")

if __name__ == '__main__':
    migrate()
