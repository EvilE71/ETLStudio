import pandas as pd
from pathlib import Path
import json

print('='*80)
print('USER DATA DETAILED INSPECTION')
print('='*80)

# Load users
user_file = list(Path('VDPFiles/tata').glob('*[Gg]ebruiker*.xlsx'))[0]
df = pd.read_excel(user_file)

print(f'\nTotal Users: {len(df)}')
print(f'Columns: {len(df.columns)}')

# Check critical issue: Gebruikersnaam
print('\n' + '='*80)
print('ISSUE: Gebruikersnaam 100% missing')
print('='*80)
print('\nSample data (first 5 users):')
print(df[['Voornaam', 'Achternaam', 'Badge code', 'Gebruikersnaam', 'E-mailadres']].head())

print('\n💡 Analysis:')
print('  - Gebruikersnaam column is completely empty')
print('  - This might be EXPECTED if VDP does not use usernames')
print('  - TelloPort might need user_identifier from Badge code or email')

# Check Badge codes
print('\n' + '='*80)
print('BADGE CODES ANALYSIS')
print('='*80)
valid_badges = df['Badge code'].dropna()
print(f'Valid badges: {len(valid_badges)} / {len(df)} ({len(valid_badges)/len(df)*100:.1f}%)')
print(f'Missing badges: {df["Badge code"].isnull().sum()}')

print('\nSample badge codes:')
print(valid_badges.head(10).tolist())

# Check missing voornames
print('\n' + '='*80)
print('MISSING VOORNAMEN')
print('='*80)
missing_names = df[df['Voornaam'].isnull()]
print(f'Found {len(missing_names)} users without Voornaam:')
if len(missing_names) > 0:
    print(missing_names[['Achternaam', 'Badge code', 'E-mailadres']])

# Check test users
print('\n' + '='*80)
print('TEST USERS')
print('='*80)
test_users = df[df['Voornaam'].astype(str).str.contains('test|demo|temp', case=False, na=False) |
                df['Achternaam'].astype(str).str.contains('test|demo|temp', case=False, na=False)]
print(f'Found {len(test_users)} potential test users:')
if len(test_users) > 0:
    print(test_users[['Voornaam', 'Achternaam', 'Badge code', 'E-mailadres']])

# User groups
print('\n' + '='*80)
print('USER GROUPS')
print('='*80)
groups = df['Gebruikersgroepen'].value_counts()
print(f'Unique user groups: {len(groups)}')
print('\nTop 10 groups:')
print(groups.head(10))

# Active users
print('\n' + '='*80)
print('ACTIVE vs INACTIVE')
print('='*80)
# Check if there's an active/inactive indicator
if 'Actief' in df.columns:
    print(df['Actief'].value_counts())
elif 'Inloggen' in df.columns:
    print('Login status:')
    print(df['Inloggen'].value_counts())

# TelloPort mapping recommendation
print('\n' + '='*80)
print('TELLOPORT MAPPING RECOMMENDATION')
print('='*80)
print('\nFor TelloPort user import, use:')
print('  user_identifier: Badge code (123 missing need handling)')
print('  user_name: Voornaam + Achternaam')
print('  user_email: E-mailadres')
print('  user_groups: Gebruikersgroepen')
print('\n⚠ Handle 123 users without Badge code:')
print('  Option 1: Generate badge code from email or name')
print('  Option 2: Skip users without badge (mark as invalid)')
print('  Option 3: S4M provides manual badge codes')
print('='*80)
