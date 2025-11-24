import pandas as pd
import os
from pathlib import Path

print('='*70)
print('TATA EXCEL FILES ANALYSIS')
print('='*70)

excel_dir = Path('Excel')
files = list(excel_dir.glob('*.xlsx'))

for filepath in sorted(files):
    print(f'\n\nFILE: {filepath.name}')
    print('-'*70)
    
    try:
        xl = pd.ExcelFile(filepath)
        
        for sheet_name in xl.sheet_names:
            df = pd.read_excel(xl, sheet_name=sheet_name)
            print(f'  {sheet_name:45} {len(df):6} rows  {len(df.columns):3} cols')
            
            # Show column names for key sheets
            if 'Tello_In' in sheet_name or 'Transform' in sheet_name:
                print(f'    Columns: {", ".join(df.columns[:5])}...')
    
    except Exception as e:
        print(f'  ERROR: {e}')

print('\n' + '='*70)
