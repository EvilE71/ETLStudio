"""
Extract TaTa Mappings from Golden Reference Excel Files
Creates editable JSON mapping files for S4M to manage
"""

import pandas as pd
from pathlib import Path
import json
from datetime import datetime

def extract_product_rename_mapping():
    """Extract product rename mapping from TATA_Products_Equipments"""
    print('\n' + '='*80)
    print('EXTRACTING: Product Rename Mapping')
    print('='*80)
    
    df = pd.read_excel('Excel/TATA_Products_Equipments (3).xlsx', 
                       sheet_name='EAN_Datasheet')
    
    # Extract Old → New product name mappings
    mappings = {}
    
    for _, row in df.iterrows():
        old_name = row.get('Old_product_name')
        new_name = row.get('New_product_name')
        
        if pd.notna(old_name) and pd.notna(new_name):
            old_name = str(old_name).strip()
            new_name = str(new_name).strip()
            
            # Only include if different
            if old_name != new_name:
                mappings[old_name] = new_name
    
    mapping_file = {
        'mapping_type': 'product_rename',
        'description': 'TaTa product name mappings (Old → New)',
        'source': 'Extracted from TATA_Products_Equipments (3).xlsx - EAN_Datasheet',
        'last_updated': datetime.now().isoformat(),
        'total_mappings': len(mappings),
        'editable': True,
        'mappings': mappings
    }
    
    output_path = Path('data/clients/tata/mappings/product_rename.json')
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(mapping_file, f, indent=2, ensure_ascii=False)
    
    print(f'✓ Extracted {len(mappings)} product rename mappings')
    print(f'✓ Saved to: {output_path}')
    
    # Show sample
    print(f'\nSample mappings:')
    for i, (old, new) in enumerate(list(mappings.items())[:5], 1):
        print(f'  {i}. "{old}" → "{new}"')
    
    return mapping_file


def extract_status_mapping():
    """Extract status code mapping"""
    print('\n' + '='*80)
    print('EXTRACTING: Status Mapping')
    print('='*80)
    
    df = pd.read_excel('Excel/TATA_Products_Equipments (3).xlsx',
                       sheet_name='Status Mapping')
    
    mappings = {}
    
    for _, row in df.iterrows():
        old_status = row.get('Huidige status')
        new_status = row.get('Nieuwe Status')
        
        if pd.notna(old_status) and pd.notna(new_status):
            mappings[str(old_status).strip()] = str(new_status).strip()
    
    mapping_file = {
        'mapping_type': 'status_mapping',
        'description': 'Equipment status mappings (VDP Dutch → TelloPort English)',
        'source': 'Extracted from TATA_Products_Equipments (3).xlsx - Status Mapping',
        'last_updated': datetime.now().isoformat(),
        'total_mappings': len(mappings),
        'editable': True,
        'mappings': mappings
    }
    
    output_path = Path('data/clients/tata/mappings/status_mapping.json')
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(mapping_file, f, indent=2, ensure_ascii=False)
    
    print(f'✓ Extracted {len(mappings)} status mappings')
    print(f'✓ Saved to: {output_path}')
    
    print(f'\nSample mappings:')
    for i, (old, new) in enumerate(list(mappings.items())[:5], 1):
        print(f'  {i}. "{old}" → "{new}"')
    
    return mapping_file


def extract_machine_rename_mapping():
    """Extract machine/module name mappings"""
    print('\n' + '='*80)
    print('EXTRACTING: Machine/Module Rename Mapping')
    print('='*80)
    
    try:
        df = pd.read_excel('Excel/SpotUnitSlotTaTaStock (5).xlsx',
                           sheet_name='Transformation_Module')
        
        mappings = {}
        
        # Check column names first
        print(f'Columns in Transformation_Module: {list(df.columns)}')
        
        # Try to find relevant columns for old → new machine names
        # This might need adjustment based on actual column names
        for col in df.columns:
            print(f'  - {col}')
        
        # Placeholder - needs actual column names
        # mappings extraction logic here
        
        mapping_file = {
            'mapping_type': 'machine_rename',
            'description': 'Vending machine/module name mappings',
            'source': 'Extracted from SpotUnitSlotTaTaStock (5).xlsx - Transformation_Module',
            'last_updated': datetime.now().isoformat(),
            'total_mappings': 0,
            'editable': True,
            'note': 'Needs manual review - column names to be verified',
            'mappings': mappings
        }
        
        output_path = Path('data/clients/tata/mappings/machine_rename.json')
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(mapping_file, f, indent=2, ensure_ascii=False)
        
        print(f'✓ Created template mapping file')
        print(f'✓ Saved to: {output_path}')
        print(f'⚠ Manual review needed - verify column mappings')
        
        return mapping_file
        
    except Exception as e:
        print(f'✗ Error extracting machine mappings: {e}')
        return None


def main():
    print('='*80)
    print('TATA MAPPING EXTRACTION TOOL')
    print('='*80)
    print('\nExtracting mappings from golden reference Excel files...')
    print('These JSON files will be editable by S4M users.')
    
    # Extract all mappings
    product_mapping = extract_product_rename_mapping()
    status_mapping = extract_status_mapping()
    machine_mapping = extract_machine_rename_mapping()
    
    print('\n' + '='*80)
    print('EXTRACTION COMPLETE')
    print('='*80)
    print('\nMapping files created in: data/clients/tata/mappings/')
    print('\n✓ product_rename.json')
    print('✓ status_mapping.json')
    print('✓ machine_rename.json (needs review)')
    print('\nS4M can now edit these JSON files to update mappings.')
    print('ETL Studio will use these mappings during transformations.')
    print('='*80)


if __name__ == '__main__':
    main()
