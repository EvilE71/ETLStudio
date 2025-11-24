import pandas as pd
from pathlib import Path

print('='*80)
print('VDP FILES DETAILED ANALYSIS - TATA')
print('='*80)

vdp_folder = Path('VDPFiles/tata')

files = {
    'Producten Catalogus': 'ProducteninTatasteelcatalogusfragment_23-11-2025-163510.xlsx',
    'Apparaten': 'Apparaten_23-11-2025-163630.xlsx',
    'Unit Types': 'Mogelijkeunittypes_23-11-2025-164101.xlsx',
    'Productgroepen': 'Eigenproductgroepen_23-11-2025-163559.xlsx',
    'Vending Voorraad': 'Vendingvoorraadoverzicht_23-11-2025-163720.xlsx'
}

for name, filename in files.items():
    filepath = vdp_folder / filename
    print(f'\n{"="*80}')
    print(f'{name.upper()}')
    print(f'File: {filename}')
    print('='*80)
    
    df = pd.read_excel(filepath)
    print(f'Rows: {len(df)}')
    print(f'Columns: {len(df.columns)}')
    print(f'\nColumn names:')
    for i, col in enumerate(df.columns, 1):
        print(f'  {i:2}. {col}')
    
    print(f'\nSample data (first 3 rows):')
    print(df.head(3).to_string())

print('\n' + '='*80)
print('SUMMARY')
print('='*80)
print('\nVDP Downloads Coverage:')
print('  ✓ Products (Catalogus): 533 products')
print('  ✓ Equipment (Apparaten): Equipment instances')
print('  ✓ Machine Config (Unit Types): Vending machine types')
print('  ✓ Stock (Vending Voorraad): Current stock levels')
print('  ✓ Product Groups: Categories')
print('\nMissing from VDP (need OctoParse):')
print('  ? Tags/RFID details')
print('  ? Certificates')  
print('  ? Users/Badges')
print('  ? Machine bin/slot configuration details')
print('='*80)
