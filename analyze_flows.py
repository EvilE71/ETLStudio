import pandas as pd
from pathlib import Path

print('='*80)
print('TATA DATA FLOW MAPPING')
print('='*80)

# Analyze key output sheets
print('\n\n=== OUTPUT SHEETS (Tello_In_*) ===\n')

# 1. Products
print('1. PRODUCTS PIPELINE')
print('-'*80)
df_product_transform = pd.read_excel('Excel/TATA_Products_Equipments (3).xlsx', 'Product_Transformatie')
df_product_output = pd.read_excel('Excel/TATA_Products_Equipments (3).xlsx', 'Tello_In_Products')

print(f'Transform sheet: {len(df_product_transform)} rows, {len(df_product_transform.columns)} columns')
print(f'Output sheet:    {len(df_product_output)} rows, {len(df_product_output.columns)} columns')
print(f'\nTransform columns: {list(df_product_transform.columns[:10])}...')
print(f'Output columns:    {list(df_product_output.columns[:10])}...')

# Check sample data
print('\nSample transform data:')
print(df_product_transform[['product_sku', 'product_name', 'product_type']].head(3))

print('\n\n2. EQUIPMENT PIPELINE')
print('-'*80)
df_equip_transform = pd.read_excel('Excel/TATA_Products_Equipments (3).xlsx', 'Equipment_Transform')
df_equip_output = pd.read_excel('Excel/TATA_Products_Equipments (3).xlsx', 'Tello_In_Equipment')

print(f'Transform sheet: {len(df_equip_transform)} rows, {len(df_equip_transform.columns)} columns')
print(f'Output sheet:    {len(df_equip_output)} rows, {len(df_equip_output.columns)} columns')
print(f'\nTransform columns: {list(df_equip_transform.columns)}')
print(f'\nOutput columns:    {list(df_equip_output.columns[:10])}...')

print('\n\n3. SPOT/SLOT/STOCK PIPELINE')
print('-'*80)
df_slot_output = pd.read_excel('Excel/SpotUnitSlotTaTaStock (5).xlsx', 'Tello_In_Spot_Slot')
df_stock_output = pd.read_excel('Excel/SpotUnitSlotTaTaStock (5).xlsx', 'Tello_In_Stock')

print(f'Spot/Slot output: {len(df_slot_output)} rows, {len(df_slot_output.columns)} columns')
print(f'Stock output:     {len(df_stock_output)} rows, {len(df_stock_output.columns)} columns')
print(f'\nSpot/Slot columns: {list(df_slot_output.columns[:8])}...')
print(f'Stock columns:     {list(df_stock_output.columns[:8])}...')

print('\n\n4. QUESTIONNAIRE PIPELINE')
print('-'*80)
df_quest_output = pd.read_excel('Excel/Questionaire_TataV0.1.xlsx', 'Tello_Out_Questionaire')
print(f'Questionnaire output: {len(df_quest_output)} rows, {len(df_quest_output.columns)} columns')

print('\n' + '='*80)
