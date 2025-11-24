"""
View and validate column mappings for TaTa pipelines.
Usage: python view_column_mappings.py [pipeline_name]
"""

import json
from pathlib import Path
from typing import Dict, Any

def load_mapping(pipeline: str, client: str = "tata") -> Dict[str, Any]:
    """Load column mapping for a pipeline."""
    mapping_file = Path(f"data/clients/{client}/mappings/column_mapping_{pipeline}.json")
    
    if not mapping_file.exists():
        raise FileNotFoundError(f"Column mapping not found: {mapping_file}")
    
    with open(mapping_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def display_mapping(pipeline: str):
    """Display column mapping in readable format."""
    mapping = load_mapping(pipeline)
    
    print(f"\n{'='*80}")
    print(f"COLUMN MAPPING: {pipeline.upper()}")
    print(f"{'='*80}")
    
    # Metadata
    meta = mapping.get('_metadata', {})
    print(f"\nDescription: {meta.get('description', 'N/A')}")
    print(f"Editable by: {meta.get('editable_by', 'N/A')}")
    print(f"Last updated: {meta.get('last_updated', 'N/A')}")
    if 'timing' in meta:
        print(f"⚠️  Timing: {meta['timing']}")
    
    # Source to Target Mappings
    print(f"\n{'SOURCE COLUMN':<40} → {'TARGET COLUMN':<40}")
    print(f"{'-'*80}")
    for source, target in mapping.get('source_to_target', {}).items():
        required = " ⚠️" if target in mapping.get('required_columns', []) else ""
        print(f"{source:<40} → {target:<40}{required}")
    
    # Calculated Fields
    if 'calculated_fields' in mapping:
        print(f"\n{'CALCULATED FIELDS':<40}")
        print(f"{'-'*80}")
        for field, config in mapping['calculated_fields'].items():
            print(f"\n{field}:")
            print(f"  Formula: {config.get('formula', 'N/A')}")
            print(f"  Description: {config.get('description', 'N/A')}")
            if 'depends_on' in config:
                print(f"  Depends on: {', '.join(config['depends_on'])}")
    
    # Transformations
    if 'transformations' in mapping:
        print(f"\n{'TRANSFORMATIONS':<40}")
        print(f"{'-'*80}")
        for field, config in mapping['transformations'].items():
            print(f"\n{field}:")
            print(f"  Type: {config.get('type', 'N/A')}")
            print(f"  Description: {config.get('description', 'N/A')}")
            if 'mapping_file' in config:
                print(f"  Mapping file: {config['mapping_file']}")
    
    # Target Columns Summary
    print(f"\n{'TARGET COLUMNS SUMMARY':<40}")
    print(f"{'-'*80}")
    print(f"Total columns: {len(mapping.get('target_columns', []))}")
    print(f"Required columns: {len(mapping.get('required_columns', []))}")
    
    required = mapping.get('required_columns', [])
    if required:
        print(f"\nRequired: {', '.join(required)}")

def list_all_mappings():
    """List all available column mappings."""
    mapping_dir = Path("data/clients/tata/mappings")
    mapping_files = list(mapping_dir.glob("column_mapping_*.json"))
    
    print(f"\n{'='*80}")
    print(f"AVAILABLE COLUMN MAPPINGS")
    print(f"{'='*80}\n")
    
    for mapping_file in sorted(mapping_files):
        pipeline = mapping_file.stem.replace("column_mapping_", "")
        
        with open(mapping_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        meta = data.get('_metadata', {})
        desc = meta.get('description', 'N/A')
        timing = meta.get('timing', 'STAGING period')
        
        print(f"{pipeline:<20} - {desc}")
        if 'CUTOVER' in timing:
            print(f"{'':20}   ⚠️  {timing}")
        print()

def validate_mapping(pipeline: str):
    """Validate column mapping consistency."""
    mapping = load_mapping(pipeline)
    issues = []
    
    # Check required columns exist in target
    required = set(mapping.get('required_columns', []))
    target = set(mapping.get('target_columns', []))
    
    missing_required = required - target
    if missing_required:
        issues.append(f"Required columns not in target: {missing_required}")
    
    # Check source mappings point to valid targets
    source_targets = set(mapping.get('source_to_target', {}).values())
    invalid_targets = source_targets - target
    if invalid_targets:
        issues.append(f"Source mappings to invalid targets: {invalid_targets}")
    
    # Check calculated fields are in target
    if 'calculated_fields' in mapping:
        calc_fields = set(mapping['calculated_fields'].keys())
        missing_calc = calc_fields - target
        if missing_calc:
            issues.append(f"Calculated fields not in target: {missing_calc}")
    
    if issues:
        print(f"\n⚠️  VALIDATION ISSUES:")
        for issue in issues:
            print(f"  - {issue}")
        return False
    else:
        print(f"\n✅ Mapping validation passed!")
        return True

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        pipeline = sys.argv[1]
        display_mapping(pipeline)
        validate_mapping(pipeline)
    else:
        list_all_mappings()
        print("\nUsage: python view_column_mappings.py [pipeline_name]")
        print("Example: python view_column_mappings.py users")
