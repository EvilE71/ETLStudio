// Theme Management

let currentTheme = null;

// Load theme from API
async function loadTheme() {
    try {
        currentTheme = await apiCall('/api/theme');
        applyThemeToDocument(currentTheme);
    } catch (error) {
        console.error('Failed to load theme:', error);
    }
}

// Apply theme to document
function applyThemeToDocument(theme) {
    const root = document.documentElement;
    
    // Apply colors
    Object.entries(theme.colors).forEach(([key, value]) => {
        root.style.setProperty(`--color-${key.replace('_', '-')}`, value);
    });
    
    // Apply fonts
    root.style.setProperty('--font-family', theme.fonts.family);
    root.style.setProperty('--font-size-base', theme.fonts.size_base);
    root.style.setProperty('--font-size-heading', theme.fonts.size_heading);
    
    // Apply spacing
    root.style.setProperty('--spacing-unit', theme.spacing.unit);
    root.style.setProperty('--border-radius', theme.spacing.border_radius);
}

// Initialize on page load
if (typeof apiCall !== 'undefined') {
    // Only load if not on settings page (settings page has inline theme)
    if (!window.location.pathname.includes('/settings')) {
        loadTheme();
    }
}
