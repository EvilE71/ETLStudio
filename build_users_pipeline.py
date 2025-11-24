"""
Users Pipeline: VDP Gebruikers → Tello_In_Users
Transforms user data from VDP export to TelloPort import format.
"""

import pandas as pd
import json
from pathlib import Path

# Paths
PROJECT_DIR = Path("data/projects/tata_vdp_telloport")
SOURCE_FILE = PROJECT_DIR / "sources" / "Gebruikers_23-11-2025-165055.xlsx"
MAPPING_FILE = PROJECT_DIR / "mappings" / "column_mapping_users.json"
OUTPUT_FILE = PROJECT_DIR / "outputs" / "Tello_In_Users.xlsx"

def load_mapping():
    """Load column mapping configuration"""
    with open(MAPPING_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_source_data():
    """Load VDP Gebruikers Excel file"""
    print(f"📂 Loading source: {SOURCE_FILE}")
    df = pd.read_excel(SOURCE_FILE)
    print(f"✅ Loaded {len(df)} users")
    return df

def apply_transformations(df, mapping):
    """Apply column mappings and transformations"""
    print("\n🔄 Applying transformations...")
    
    # Create new dataframe with mapped columns
    result = pd.DataFrame()
    
    # Map source columns to target columns
    for source_col, target_col in mapping['source_to_target'].items():
        if source_col in df.columns:
            result[target_col] = df[source_col]
        else:
            print(f"⚠️  Warning: Source column '{source_col}' not found")
            result[target_col] = None
    
    # Apply transformations
    transforms = mapping.get('transformations', {})
    
    # Combine first_name + last_name → user_name
    if 'user_name' in transforms:
        transform = transforms['user_name']
        if transform['type'] == 'combine_fields':
            fields = transform['fields']
            separator = transform['separator']
            result['user_name'] = result[fields].apply(
                lambda row: separator.join([str(x) for x in row if pd.notna(x)]), 
                axis=1
            )
            # Remove intermediate fields
            result = result.drop(columns=fields, errors='ignore')
            print(f"✅ Combined {fields} → user_name")
    
    # Trim and uppercase badge codes
    if 'user_badge' in transforms and 'user_badge' in result.columns:
        result['user_badge'] = result['user_badge'].apply(
            lambda x: str(x).strip().upper() if pd.notna(x) else None
        )
        print("✅ Cleaned user_badge (trim + uppercase)")
    
    # Select only target columns in correct order
    target_cols = [col for col in mapping['target_columns'] if col in result.columns]
    result = result[target_cols]
    
    return result

def validate_output(df, mapping):
    """Validate output data quality"""
    print("\n🔍 Validating output...")
    
    issues = []
    
    # Check required columns
    for col in mapping['required_columns']:
        null_count = df[col].isna().sum()
        if null_count > 0:
            issues.append(f"⚠️  {col}: {null_count} empty values")
    
    # Check duplicates
    if 'user_badge' in df.columns:
        duplicates = df['user_badge'].duplicated().sum()
        if duplicates > 0:
            issues.append(f"⚠️  {duplicates} duplicate badges")
    
    if issues:
        print("\n".join(issues))
    else:
        print("✅ No validation issues")
    
    return issues

def save_output(df):
    """Save transformed data to Excel"""
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    print(f"\n💾 Saving output: {OUTPUT_FILE}")
    df.to_excel(OUTPUT_FILE, index=False)
    print(f"✅ Saved {len(df)} users to {OUTPUT_FILE.name}")

def main():
    print("=" * 60)
    print("🚀 USERS PIPELINE: VDP → TelloPort")
    print("=" * 60)
    
    # Load
    mapping = load_mapping()
    df_source = load_source_data()
    
    # Transform
    df_output = apply_transformations(df_source, mapping)
    
    # Validate
    issues = validate_output(df_output, mapping)
    
    # Save
    save_output(df_output)
    
    print("\n" + "=" * 60)
    print("✅ PIPELINE COMPLETE!")
    print("=" * 60)
    print(f"\nOutput columns: {list(df_output.columns)}")
    print(f"Sample row:\n{df_output.iloc[0]}")

if __name__ == "__main__":
    main()
