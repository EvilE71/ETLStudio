"""
Template Engine - Manage ETL templates based on Excel patterns
"""

import json
from pathlib import Path
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class TemplateEngine:
    """Manages ETL templates for common Excel processing patterns"""
    
    def __init__(self, template_folder: Path):
        self.template_folder = template_folder
        self.template_folder.mkdir(parents=True, exist_ok=True)
    
    def list_templates(self) -> List[Dict[str, Any]]:
        """List all available templates"""
        templates = []
        
        for template_file in self.template_folder.glob('*.json'):
            try:
                with open(template_file, 'r', encoding='utf-8') as f:
                    template = json.load(f)
                    templates.append({
                        'name': template_file.stem,
                        'description': template.get('description', ''),
                        'created': template.get('created', '')
                    })
            except Exception as e:
                logger.error(f"Error loading template {template_file}: {str(e)}")
        
        return templates
    
    def get_template(self, name: str) -> Dict[str, Any]:
        """Get a specific template by name"""
        template_path = self.template_folder / f"{name}.json"
        
        if not template_path.exists():
            raise FileNotFoundError(f"Template '{name}' not found")
        
        with open(template_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def create_template(self, name: str, config: Dict[str, Any]) -> None:
        """Create a new template"""
        template_path = self.template_folder / f"{name}.json"
        
        with open(template_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Template created: {name}")
    
    def generate_template_from_analysis(self, analysis: Dict[str, Any], name: str) -> Dict[str, Any]:
        """Generate a template based on Excel analysis results"""
        
        # Create template configuration based on detected patterns
        template = {
            'name': name,
            'description': f'Auto-generated template from analysis',
            'sheets': []
        }
        
        for sheet_name, details in analysis['details'].items():
            sheet_config = {
                'name': sheet_name,
                'columns': [],
                'transformations': []
            }
            
            # Add column configurations
            for col in details['columns']:
                col_config = {
                    'source': col['name'],
                    'target': col['name'].lower().replace(' ', '_'),
                    'type': self._map_dtype(col['dtype']),
                    'nullable': col['null_count'] > 0
                }
                
                # Add transformations based on pattern
                if col.get('pattern') == 'date_iso':
                    col_config['transformation'] = 'parse_date'
                elif col.get('pattern') == 'numeric_string':
                    col_config['transformation'] = 'to_number'
                
                sheet_config['columns'].append(col_config)
            
            template['sheets'].append(sheet_config)
        
        return template
    
    def _map_dtype(self, dtype: str) -> str:
        """Map pandas dtype to template type"""
        if 'int' in dtype:
            return 'integer'
        elif 'float' in dtype:
            return 'float'
        elif 'bool' in dtype:
            return 'boolean'
        elif 'datetime' in dtype:
            return 'datetime'
        else:
            return 'string'
