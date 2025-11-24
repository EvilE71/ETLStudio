"""
Migration script: Add theme tables and migrate theme.json to database
"""

import json
import os
from backend.models import init_db, get_session, PlatformTheme

def migrate_themes():
    """Create theme tables and load default theme"""
    print("Initializing database with new theme tables...")
    init_db()
    
    session = get_session()
    
    try:
        # Check if default theme already exists
        existing = session.query(PlatformTheme).filter_by(is_active=True).first()
        if existing:
            print(f"✅ Active platform theme already exists: {existing.name}")
            return
        
        # Load default theme from config/theme.json
        theme_path = 'config/theme.json'
        if not os.path.exists(theme_path):
            print(f"❌ Theme file not found: {theme_path}")
            return
        
        with open(theme_path, 'r', encoding='utf-8') as f:
            theme_data = json.load(f)
        
        # Create platform theme
        platform_theme = PlatformTheme(
            name=theme_data.get('name', 'Default Theme'),
            is_active=True,
            colors_json=json.dumps(theme_data['colors']),
            fonts_json=json.dumps(theme_data['fonts']),
            spacing_json=json.dumps(theme_data['spacing']),
            logo_path=None  # Will be set via upload
        )
        
        session.add(platform_theme)
        session.commit()
        
        print(f"✅ Created platform theme: {platform_theme.name}")
        print(f"   ID: {platform_theme.id}")
        print(f"   Colors: {len(json.loads(platform_theme.colors_json))} defined")
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error during migration: {str(e)}")
        raise
    finally:
        session.close()


if __name__ == '__main__':
    migrate_themes()
