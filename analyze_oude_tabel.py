"""
Analyze Machine_Unit_Oude_Tabel to understand vending machine bin configuration.
This file is from VDP and contains the original bin/slot configuration.
"""

import pandas as pd
from pathlib import Path
import json

def analyze_oude_tabel():
    """Analyze the Oude Tabel file structure."""
    
    file_path = Path("VDPFiles/tata/Machine_Unit_Oude_Tabel_TAT_V2.xlsx")
    df = pd.read_excel(file_path)
    
    print("="*80)
    print("OUDE TABEL ANALYSIS")
    print("="*80)
    
    print(f"\nTotal Records: {len(df):,}")
    print(f"Shape: {df.shape}")
    
    print(f"\n{'COLUMN':<20} {'TYPE':<15} {'UNIQUE':<10} {'NULL %':<10}")
    print("-"*80)
    for col in df.columns:
        dtype = str(df[col].dtype)
        unique = df[col].nunique()
        null_pct = (df[col].isna().sum() / len(df) * 100)
        print(f"{col:<20} {dtype:<15} {unique:<10} {null_pct:<10.1f}%")
    
    # Machine analysis
    print("\n" + "="*80)
    print("MACHINES")
    print("="*80)
    print(f"\nTotal machines: {df['Text'].nunique()}")
    
    machine_summary = df.groupby('Text').agg({
        'Logical': ['min', 'max', 'count'],
        'Positie': 'nunique',
        'Unit_type': 'nunique',
        'Bin_type': 'nunique'
    }).round(0)
    
    machine_summary.columns = ['Logical_Min', 'Logical_Max', 'Total_Bins', 'Modules', 'Unit_Types', 'Bin_Types']
    print("\nTop 10 machines by bin count:")
    print(machine_summary.sort_values('Total_Bins', ascending=False).head(10))
    
    # Module (Positie) analysis
    print("\n" + "="*80)
    print("MODULES (Positie)")
    print("="*80)
    print(f"\nUnique module positions: {df['Positie'].nunique()}")
    print(f"Module identifiers: {sorted(df['Positie'].unique())}")
    
    # Unit type analysis
    print("\n" + "="*80)
    print("UNIT TYPES")
    print("="*80)
    unit_counts = df['Unit_type'].value_counts()
    print(f"\nTotal unique unit types: {len(unit_counts)}")
    print("\nTop 10 unit types:")
    print(unit_counts.head(10))
    
    # Bin type analysis
    print("\n" + "="*80)
    print("BIN TYPES")
    print("="*80)
    bin_counts = df['Bin_type'].value_counts()
    print(f"\nTotal unique bin types: {len(bin_counts)}")
    print("\nTop 10 bin types:")
    print(bin_counts.head(10))
    
    # Sample machine breakdown
    print("\n" + "="*80)
    print("SAMPLE MACHINE: S4MATIC0101")
    print("="*80)
    
    machine = df[df['Text'].str.contains('S4MATIC0101')]
    
    print(f"\nTotal bins: {len(machine)}")
    print(f"Modules (Positie): {machine['Positie'].unique()}")
    print(f"Unit types: {machine['Unit_type'].unique()}")
    
    print("\nBins per module:")
    module_bins = machine.groupby('Positie').size().sort_values(ascending=False)
    print(module_bins)
    
    print("\nFirst 30 bins configuration:")
    print(machine[['Positie', 'Unit_type', 'Logical', 'Bin_type']].head(30).to_string(index=False))
    
    # Data quality checks
    print("\n" + "="*80)
    print("DATA QUALITY")
    print("="*80)
    
    issues = []
    
    # Check for duplicates
    duplicates = df.duplicated(subset=['Text', 'Logical']).sum()
    if duplicates > 0:
        issues.append(f"Duplicate Machine+Logical combinations: {duplicates}")
    
    # Check for missing values
    for col in df.columns:
        missing = df[col].isna().sum()
        if missing > 0:
            issues.append(f"Missing values in {col}: {missing}")
    
    if issues:
        print("\n⚠️  Issues found:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("\n✅ No data quality issues detected!")
    
    # Save summary
    summary = {
        "total_records": len(df),
        "total_machines": df['Text'].nunique(),
        "total_bins": len(df),
        "total_modules": df['Positie'].nunique(),
        "total_unit_types": df['Unit_type'].nunique(),
        "total_bin_types": df['Bin_type'].nunique(),
        "machines": machine_summary.to_dict('index'),
        "unit_types": unit_counts.to_dict(),
        "bin_types": bin_counts.to_dict()
    }
    
    output_file = Path("data/clients/tata/oude_tabel_analysis.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    print(f"\n📊 Summary saved to: {output_file}")

if __name__ == "__main__":
    analyze_oude_tabel()
