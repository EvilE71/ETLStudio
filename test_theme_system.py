"""
Test Theme System
Verify theme inheritance works correctly
"""

from backend.models import get_session, User
from backend.theme_service import ThemeService

def test_theme_system():
    """Test the hierarchical theme system"""
    
    print("=" * 60)
    print("THEME SYSTEM TEST")
    print("=" * 60)
    
    theme_service = ThemeService()
    session = get_session()
    
    # Get a user
    user = session.query(User).filter_by(email='admin@s4m.nl').first()
    
    if not user:
        print("❌ User not found. Create S4M tenant first with create_s4m_tenant.py")
        return
    
    print(f"\n✅ Testing with user: {user.email}")
    print(f"   Role: {user.role}")
    print(f"   Tenant ID: {user.tenant_id}")
    
    # Test 1: Get default theme (no customization)
    print("\n" + "─" * 60)
    print("TEST 1: Default Theme (Platform level)")
    print("─" * 60)
    
    theme = theme_service.get_theme()
    print(f"Primary color: {theme['colors']['primary']}")
    print(f"Background: {theme['colors']['background']}")
    print(f"Font: {theme['fonts']['family'][:50]}...")
    print(f"Spacing: {theme['spacing']['unit']}")
    
    # Test 2: Get presets
    print("\n" + "─" * 60)
    print("TEST 2: Available Presets")
    print("─" * 60)
    
    presets = theme_service.get_theme_presets()
    for preset_name in presets.keys():
        print(f"  • {preset_name}")
    
    # Test 3: Test tenant theme (if user has tenant)
    if user.tenant_id:
        print("\n" + "─" * 60)
        print("TEST 3: Tenant Theme Inheritance")
        print("─" * 60)
        
        tenant_theme = theme_service.get_theme(tenant_id=str(user.tenant_id))
        print(f"Tenant ID: {user.tenant_id}")
        print(f"Primary color: {tenant_theme['colors']['primary']}")
        
        # Test saving tenant theme (S4M colors)
        if user.role in ['platform_owner', 'customer_owner']:
            print("\n" + "─" * 60)
            print("TEST 4: Save Tenant Theme (S4M Preset)")
            print("─" * 60)
            
            s4m_theme = {
                'colors': {
                    'primary': '#1e40af',
                    'secondary': '#059669'
                },
                'fonts': {
                    'family': '-apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, sans-serif',
                    'size_base': '14px',
                    'size_heading': '24px'
                },
                'spacing': {
                    'unit': '8px',
                    'border_radius': '6px'
                }
            }
            
            try:
                saved = theme_service.save_tenant_theme(user, str(user.tenant_id), s4m_theme)
                print(f"✅ Saved tenant theme: {saved.id}")
                
                # Verify it was saved
                reloaded = theme_service.get_theme(tenant_id=str(user.tenant_id))
                print(f"   New primary color: {reloaded['colors']['primary']}")
                print(f"   Inherited success color: {reloaded['colors']['success']}")
                
            except Exception as e:
                print(f"❌ Error: {str(e)}")
    
    # Test 5: App-level theme
    print("\n" + "─" * 60)
    print("TEST 5: App-Level Theme")
    print("─" * 60)
    
    if user.tenant_id and user.role in ['platform_owner', 'customer_owner']:
        etl_theme = {
            'colors': {
                'primary': '#2563eb'  # ETL Studio blue
            }
        }
        
        try:
            app_theme = theme_service.save_app_theme(
                user, 
                str(user.tenant_id), 
                'etl-studio', 
                etl_theme
            )
            print(f"✅ Saved ETL Studio theme: {app_theme.id}")
            
            # Get theme with full inheritance
            final = theme_service.get_theme(
                tenant_id=str(user.tenant_id),
                app_name='etl-studio'
            )
            print(f"   App primary: {final['colors']['primary']}")
            print(f"   Tenant secondary: {final['colors']['secondary']}")
            print(f"   Platform success: {final['colors']['success']}")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    print("\n" + "=" * 60)
    print("✅ THEME SYSTEM TEST COMPLETE")
    print("=" * 60)
    print("\nNext step: Visit http://localhost:5001/settings/theme")
    print("(Must be logged in as platform_owner, reseller_admin, or customer_owner)")
    
    session.close()


if __name__ == '__main__':
    test_theme_system()
