"""
Theme Service - Hierarchical theme management with inheritance
Platform → Tenant → App inheritance chain
"""

import json
from typing import Dict, Optional, Any
from backend.models import get_session, PlatformTheme, TenantTheme, AppTheme, User

class ThemeService:
    """Manage platform, tenant, and app themes with inheritance"""
    
    DEFAULT_THEME = {
        "colors": {
            "primary": "#2563eb",
            "secondary": "#7c3aed",
            "success": "#10b981",
            "warning": "#f59e0b",
            "danger": "#ef4444",
            "background": "#ffffff",
            "surface": "#f9fafb",
            "text": "#111827",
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
        }
    }
    
    def get_theme(self, tenant_id: Optional[str] = None, app_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get theme with inheritance: App → Tenant → Platform → Default
        
        Args:
            tenant_id: Tenant UUID (optional)
            app_name: App name like 'etl-studio' (optional)
        
        Returns:
            Complete theme dict with all properties resolved
        """
        import uuid
        session = get_session()
        
        try:
            # Start with default theme
            theme = self.DEFAULT_THEME.copy()
            
            # Layer 1: Platform theme
            platform_theme = session.query(PlatformTheme).filter_by(is_active=True).first()
            if platform_theme:
                theme = self._merge_theme(theme, platform_theme.to_dict())
            
            # Layer 2: Tenant theme
            if tenant_id:
                # Convert string to UUID if needed
                tenant_uuid = uuid.UUID(tenant_id) if isinstance(tenant_id, str) else tenant_id
                tenant_theme = session.query(TenantTheme).filter_by(tenant_id=tenant_uuid).first()
                if tenant_theme:
                    theme = self._merge_theme(theme, tenant_theme.to_dict())
            
            # Layer 3: App theme
            if tenant_id and app_name:
                tenant_uuid = uuid.UUID(tenant_id) if isinstance(tenant_id, str) else tenant_id
                app_theme = session.query(AppTheme).filter_by(
                    tenant_id=tenant_uuid,
                    app_name=app_name
                ).first()
                if app_theme:
                    theme = self._merge_theme(theme, app_theme.to_dict())
            
            return theme
            
        finally:
            session.close()
    
    def _merge_theme(self, base: Dict, override: Dict) -> Dict:
        """Merge override theme into base theme"""
        result = base.copy()
        
        # Merge colors
        if 'colors' in override:
            result['colors'] = {**base.get('colors', {}), **override['colors']}
        
        # Merge fonts
        if 'fonts' in override:
            result['fonts'] = {**base.get('fonts', {}), **override['fonts']}
        
        # Merge spacing
        if 'spacing' in override:
            result['spacing'] = {**base.get('spacing', {}), **override['spacing']}
        
        # Override logo
        if override.get('logo_path'):
            result['logo_path'] = override['logo_path']
        
        return result
    
    def save_platform_theme(self, user: User, theme_data: Dict[str, Any]) -> PlatformTheme:
        """
        Save platform-wide theme (Platform Owner only)
        
        Args:
            user: User making the change (must be platform_owner)
            theme_data: Theme properties (colors, fonts, spacing)
        
        Returns:
            Updated PlatformTheme object
        """
        if user.role != 'platform_owner':
            raise PermissionError("Only Platform Owner can modify platform theme")
        
        session = get_session()
        
        try:
            # Deactivate all existing platform themes
            session.query(PlatformTheme).update({'is_active': False})
            
            # Create new active theme
            platform_theme = PlatformTheme(
                name=theme_data.get('name', 'Custom Platform Theme'),
                is_active=True,
                colors_json=json.dumps(theme_data['colors']),
                fonts_json=json.dumps(theme_data['fonts']),
                spacing_json=json.dumps(theme_data['spacing']),
                logo_path=theme_data.get('logo_path'),
                created_by=user.id
            )
            
            session.add(platform_theme)
            session.commit()
            session.refresh(platform_theme)
            
            # Convert to dict before closing session
            result = platform_theme.to_dict()
            return result
            
        except Exception as e:
            session.rollback()
            raise
        finally:
            session.close()
    
    def save_tenant_theme(self, user: User, tenant_id: str, theme_data: Dict[str, Any]) -> TenantTheme:
        """
        Save tenant-specific theme (Customer Owner or higher)
        
        Args:
            user: User making the change
            tenant_id: Tenant UUID
            theme_data: Partial theme (only override what changes)
        
        Returns:
            Updated TenantTheme object
        """
        import uuid
        
        # Permission check
        allowed_roles = ['platform_owner', 'reseller_admin', 'customer_owner']
        if user.role not in allowed_roles:
            raise PermissionError(f"Role {user.role} cannot modify tenant theme")
        
        # Tenant access check
        if user.role == 'customer_owner' and str(user.tenant_id) != tenant_id:
            raise PermissionError("Cannot modify other tenant's theme")
        
        session = get_session()
        
        try:
            # Convert to UUID
            tenant_uuid = uuid.UUID(tenant_id) if isinstance(tenant_id, str) else tenant_id
            
            # Get or create tenant theme
            tenant_theme = session.query(TenantTheme).filter_by(tenant_id=tenant_uuid).first()
            
            if tenant_theme:
                # Update existing
                if 'colors' in theme_data:
                    tenant_theme.colors_json = json.dumps(theme_data['colors'])
                if 'fonts' in theme_data:
                    tenant_theme.fonts_json = json.dumps(theme_data['fonts'])
                if 'spacing' in theme_data:
                    tenant_theme.spacing_json = json.dumps(theme_data['spacing'])
                if 'logo_path' in theme_data:
                    tenant_theme.logo_path = theme_data['logo_path']
            else:
                # Create new
                tenant_theme = TenantTheme(
                    tenant_id=tenant_uuid,
                    colors_json=json.dumps(theme_data.get('colors')) if 'colors' in theme_data else None,
                    fonts_json=json.dumps(theme_data.get('fonts')) if 'fonts' in theme_data else None,
                    spacing_json=json.dumps(theme_data.get('spacing')) if 'spacing' in theme_data else None,
                    logo_path=theme_data.get('logo_path'),
                    created_by=user.id
                )
                session.add(tenant_theme)
            
            session.commit()
            session.refresh(tenant_theme)  # Refresh to get latest data
            
            # Convert to dict before closing session
            result = tenant_theme.to_dict()
            return result
            
        except Exception as e:
            session.rollback()
            raise
        finally:
            session.close()
    
    def save_app_theme(self, user: User, tenant_id: str, app_name: str, theme_data: Dict[str, Any]) -> AppTheme:
        """
        Save app-specific theme (Customer Owner or higher)
        
        Args:
            user: User making the change
            tenant_id: Tenant UUID
            app_name: App identifier (etl-studio, testing-app, etc.)
            theme_data: Partial theme
        
        Returns:
            Updated AppTheme object
        """
        import uuid
        
        # Same permission checks as tenant theme
        allowed_roles = ['platform_owner', 'reseller_admin', 'customer_owner']
        if user.role not in allowed_roles:
            raise PermissionError(f"Role {user.role} cannot modify app theme")
        
        if user.role == 'customer_owner' and str(user.tenant_id) != tenant_id:
            raise PermissionError("Cannot modify other tenant's app theme")
        
        session = get_session()
        
        try:
            # Convert to UUID
            tenant_uuid = uuid.UUID(tenant_id) if isinstance(tenant_id, str) else tenant_id
            
            # Get or create app theme
            app_theme = session.query(AppTheme).filter_by(
                tenant_id=tenant_uuid,
                app_name=app_name
            ).first()
            
            if app_theme:
                # Update existing
                if 'colors' in theme_data:
                    app_theme.colors_json = json.dumps(theme_data['colors'])
                if 'fonts' in theme_data:
                    app_theme.fonts_json = json.dumps(theme_data['fonts'])
                if 'spacing' in theme_data:
                    app_theme.spacing_json = json.dumps(theme_data['spacing'])
                if 'logo_path' in theme_data:
                    app_theme.logo_path = theme_data['logo_path']
            else:
                # Create new
                app_theme = AppTheme(
                    tenant_id=tenant_uuid,
                    app_name=app_name,
                    colors_json=json.dumps(theme_data.get('colors')) if 'colors' in theme_data else None,
                    fonts_json=json.dumps(theme_data.get('fonts')) if 'fonts' in theme_data else None,
                    spacing_json=json.dumps(theme_data.get('spacing')) if 'spacing' in theme_data else None,
                    logo_path=theme_data.get('logo_path'),
                    created_by=user.id
                )
                session.add(app_theme)
            
            session.commit()
            session.refresh(app_theme)
            result = app_theme.to_dict()
            return result
            
        except Exception as e:
            session.rollback()
            raise
        finally:
            session.close()
    
    def get_theme_presets(self) -> Dict[str, Dict]:
        """Get predefined theme presets"""
        return {
            "Light": {
                "colors": {
                    "primary": "#2563eb",
                    "secondary": "#7c3aed",
                    "success": "#10b981",
                    "warning": "#f59e0b",
                    "danger": "#ef4444",
                    "background": "#ffffff",
                    "surface": "#f9fafb",
                    "text": "#111827",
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
                }
            },
            "Dark": {
                "colors": {
                    "primary": "#3b82f6",
                    "secondary": "#8b5cf6",
                    "success": "#10b981",
                    "warning": "#f59e0b",
                    "danger": "#ef4444",
                    "background": "#111827",
                    "surface": "#1f2937",
                    "text": "#f9fafb",
                    "text_secondary": "#9ca3af"
                },
                "fonts": {
                    "family": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif",
                    "size_base": "14px",
                    "size_heading": "24px"
                },
                "spacing": {
                    "unit": "8px",
                    "border_radius": "8px"
                }
            },
            "S4M": {
                "colors": {
                    "primary": "#1e40af",
                    "secondary": "#059669",
                    "success": "#10b981",
                    "warning": "#f59e0b",
                    "danger": "#dc2626",
                    "background": "#ffffff",
                    "surface": "#f8fafc",
                    "text": "#0f172a",
                    "text_secondary": "#64748b"
                },
                "fonts": {
                    "family": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif",
                    "size_base": "14px",
                    "size_heading": "24px"
                },
                "spacing": {
                    "unit": "8px",
                    "border_radius": "6px"
                }
            },
            "TaTa Steel": {
                "colors": {
                    "primary": "#003d7a",
                    "secondary": "#ff6600",
                    "success": "#10b981",
                    "warning": "#f59e0b",
                    "danger": "#dc2626",
                    "background": "#ffffff",
                    "surface": "#f5f5f5",
                    "text": "#1a1a1a",
                    "text_secondary": "#666666"
                },
                "fonts": {
                    "family": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif",
                    "size_base": "14px",
                    "size_heading": "24px"
                },
                "spacing": {
                    "unit": "8px",
                    "border_radius": "4px"
                }
            }
        }
