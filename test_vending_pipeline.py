"""
Test Vending Configuration Pipeline
Transforms Oude Tabel → Tello_In_Spot_Slot
"""

import sys
import logging
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

from etl.vending_pipeline import VendingPipeline

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    print("="*80)
    print("VENDING CONFIGURATION PIPELINE TEST")
    print("="*80)
    
    # Initialize pipeline
    pipeline = VendingPipeline(client="tata")
    print("\n✓ Pipeline initialized")
    
    # Source file
    source_file = Path("VDPFiles/tata/Machine_Unit_Oude_Tabel_TAT_V2.xlsx")
    print(f"\n✓ Source file: {source_file}")
    
    # Transform
    print("\n🔄 Transforming...")
    df_output = pipeline.transform(source_file)
    
    # Display results
    print("\n" + "="*80)
    print("TRANSFORMATION RESULTS")
    print("="*80)
    
    print(f"\nTotal records: {len(df_output):,}")
    print(f"Total columns: {len(df_output.columns)}")
    
    print("\nColumns:")
    for col in df_output.columns:
        non_null = df_output[col].notna().sum()
        print(f"  {col:<30} {non_null:>6} non-null")
    
    if 'spot_name' in df_output.columns:
        print(f"\nUnique machines: {df_output['spot_name'].nunique()}")
        print("\nBins per machine:")
        machine_counts = df_output['spot_name'].value_counts().head(10)
        for machine, count in machine_counts.items():
            print(f"  {machine:<30} {count:>4} bins")
    
    if 'slot_type' in df_output.columns:
        print(f"\nUnique slot types: {df_output['slot_type'].nunique()}")
        print("\nTop slot types:")
        slot_counts = df_output['slot_type'].value_counts().head(5)
        for slot_type, count in slot_counts.items():
            print(f"  {slot_type:<30} {count:>6}")
    
    # Check calculated fields
    if 'slot_location_x' in df_output.columns and 'slot_location_y' in df_output.columns:
        print("\n✓ X/Y coordinates calculated")
        print(f"  X range: {df_output['slot_location_x'].min():.0f} - {df_output['slot_location_x'].max():.0f}")
        print(f"  Y range: {df_output['slot_location_y'].min():.0f} - {df_output['slot_location_y'].max():.0f}")
    
    # Show sample records
    print("\n" + "="*80)
    print("SAMPLE RECORDS (First 10)")
    print("="*80)
    
    display_cols = ['spot_name', 'module_index', 'slot_index', 'slot_type', 'slot_location_x', 'slot_location_y']
    available_display_cols = [col for col in display_cols if col in df_output.columns]
    
    print(df_output[available_display_cols].head(10).to_string(index=False))
    
    # Save output
    output_file = Path("data/processed/tata/Tello_In_Spot_Slot.xlsx")
    print(f"\n💾 Saving to: {output_file}")
    
    summary = pipeline.save_output(df_output, output_file)
    
    print("\n✅ Pipeline test complete!")
    print(f"\nOutput: {output_file}")
    print(f"Summary: {output_file.parent / (output_file.stem + '_summary.json')}")

if __name__ == "__main__":
    main()
