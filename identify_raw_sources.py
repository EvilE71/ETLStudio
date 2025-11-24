import pandas as pd

print('='*80)
print('IDENTIFICATIE: RAW INPUT FILES vs TRANSFORM SHEETS')
print('='*80)

# Analyze TATA_Products_Equipments file
print('\nFILE: TATA_Products_Equipments (3).xlsx')
print('-'*80)

xl = pd.ExcelFile('Excel/TATA_Products_Equipments (3).xlsx')

raw_sources = []
transform_sheets = []
output_sheets = []
mapping_sheets = []

for sheet in xl.sheet_names:
    df = pd.read_excel(xl, sheet)
    
    if 'Excel_Download' in sheet or 'Scrape' in sheet:
        raw_sources.append((sheet, len(df), len(df.columns)))
    elif 'DataSheet' in sheet or 'Datasheet' in sheet:
        raw_sources.append((sheet, len(df), len(df.columns)))
    elif 'Transform' in sheet:
        transform_sheets.append((sheet, len(df), len(df.columns)))
    elif 'Tello_In' in sheet or 'Tello_Out' in sheet:
        output_sheets.append((sheet, len(df), len(df.columns)))
    elif 'Mapping' in sheet or 'Benamingen' in sheet:
        mapping_sheets.append((sheet, len(df), len(df.columns)))

print('\nRAW SOURCES (van VDP/OctoParse):')
for name, rows, cols in raw_sources:
    print(f'  {name:45} {rows:6} rows  {cols:3} cols')

print('\nMAPPING TABLES (TaTa requirements):')
for name, rows, cols in mapping_sheets:
    print(f'  {name:45} {rows:6} rows  {cols:3} cols')

print('\nTRANSFORM SHEETS (jouw huidige Excel werk):')
for name, rows, cols in transform_sheets:
    print(f'  {name:45} {rows:6} rows  {cols:3} cols')

print('\nOUTPUT (naar TelloPort):')
for name, rows, cols in output_sheets:
    print(f'  {name:45} {rows:6} rows  {cols:3} cols')

print('\n\nFILE: SpotUnitSlotTaTaStock (5).xlsx')
print('-'*80)

xl2 = pd.ExcelFile('Excel/SpotUnitSlotTaTaStock (5).xlsx')

for sheet in xl2.sheet_names:
    df = pd.read_excel(xl2, sheet)
    if 'Raw_In' in sheet or 'DataSheet' in sheet or 'Datasheet' in sheet:
        print(f'RAW: {sheet:45} {len(df):6} rows')
    elif 'Transform' in sheet:
        print(f'TRANSFORM: {sheet:45} {len(df):6} rows')
    elif 'Tello_In' in sheet or 'Tello_Out' in sheet:
        print(f'OUTPUT: {sheet:45} {len(df):6} rows')

print('\n' + '='*80)
print('\nCONCLUSIE: Welke files krijg je ECHT van VDP/OctoParse?')
print('='*80)
