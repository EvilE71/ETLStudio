"""
VDP File Scanner - Analyze raw VDP/OctoParse files
Run this after placing files in VDPFiles/<client>/ folder
"""

import sys
sys.path.append('backend')

from pathlib import Path
from etl.vdp_file_validator import VDPFileValidator
import json
import argparse

def main():
    parser = argparse.ArgumentParser(description='Scan VDP files for a client')
    parser.add_argument('--client', type=str, default='tata', 
                       help='Client name (default: tata)')
    args = parser.parse_args()
    
    client_name = args.client
    
    print('='*80)
    print(f'VDP FILES SCANNER - CLIENT: {client_name.upper()}')
    print('='*80)
    print(f'\nScanning VDPFiles/{client_name}/ for raw input files...\n')
    
    vdp_folder = Path('VDPFiles') / client_name
    
    if not vdp_folder.exists():
        print(f'❌ ERROR: Folder VDPFiles/{client_name}/ does not exist!')
        print(f'\nCreate it first:')
        print(f'  mkdir VDPFiles\\{client_name}')
        print(f'\nThen place VDP/OctoParse files there and re-run this script.')
        return
    
    validator = VDPFileValidator(vdp_folder, client_name)
    
    # Scan and register all files
    inventory = validator.scan_and_register()
    
    # Display results
    print(f'\nFound {len(inventory["files"])} file(s):')
    print('-'*80)
    
    for file_info in inventory['files']:
        purpose = validator.get_file_purpose_hints(file_info['filename'])
        print(f'\n📄 {file_info["filename"]}')
        print(f'   Purpose: {purpose}')
        print(f'   Type: {file_info["type"]}')
        print(f'   Size: {file_info["size_mb"]:.2f} MB')
        
        if file_info['type'] == 'excel':
            print(f'   Sheets: {file_info["sheet_count"]}')
            for sheet in file_info['sheets'][:3]:  # Show first 3 sheets
                print(f'      - {sheet["name"]:40} ({sheet["column_count"]} columns)')
            if len(file_info['sheets']) > 3:
                print(f'      ... and {len(file_info["sheets"]) - 3} more sheets')
        else:
            print(f'   Columns: {file_info["column_count"]}')
            print(f'   Rows: {file_info["total_rows"]}')
    
    # Save inventory for future validation
    inventory_file = Path(f'data/clients/{client_name}/vdp_file_inventory.json')
    inventory_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(inventory_file, 'w', encoding='utf-8') as f:
        json.dump(inventory, f, indent=2, ensure_ascii=False)
    
    print('\n' + '='*80)
    print(f'✓ Inventory saved to: {inventory_file}')
    print(f'\nThis inventory will be used to validate future uploads for {client_name}.')
    print('If file structure changes, re-run: python scan_vdp_files.py --client ' + client_name)
    print('='*80)
    print(f'\n💡 Next steps:')
    print(f'  1. Review inventory: data/clients/{client_name}/vdp_file_inventory.json')
    print(f'  2. Configure mappings: data/clients/{client_name}/mappings/')
    print(f'  3. Build pipeline templates: data/clients/{client_name}/templates/')
    print('='*80)

if __name__ == '__main__':
    main()
