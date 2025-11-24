"""
Vending Configuration Pipeline: Oude Tabel → Tello_In_Spot_Slot
Transforms VDP machine bin configuration into TelloPort spot/slot format.
"""

import pandas as pd
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class VendingPipeline:
    """Transform vending machine configuration to TelloPort format."""
    
    def __init__(self, client: str = "tata"):
        self.client = client
        self.client_dir = Path(f"data/clients/{client}")
        self.mapping = self._load_column_mapping()
        
    def _load_column_mapping(self) -> Dict[str, Any]:
        """Load column mapping configuration."""
        mapping_file = self.client_dir / "mappings" / "column_mapping_spot_slot.json"
        
        with open(mapping_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _apply_filters(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply S4M filter rules to exclude specific bins."""
        filters = self.mapping.get('filters', {}).get('exclude_records', {})
        conditions = filters.get('conditions', [])
        
        if not conditions:
            return df
        
        original_count = len(df)
        mask = pd.Series([False] * len(df), index=df.index)
        
        for condition in conditions:
            field = condition['field']
            operator = condition['operator']
            value = condition['value']
            case_sensitive = condition.get('case_sensitive', False)
            
            # Map to source column names
            if field == 'module_type':
                source_col = 'Unit_type'
            elif field == 'slot_type':
                source_col = 'Bin_type'
            else:
                source_col = field
            
            if source_col not in df.columns:
                logger.warning(f"Filter column {source_col} not found in data")
                continue
            
            # Apply condition
            if operator == 'contains':
                if case_sensitive:
                    condition_mask = df[source_col].str.contains(value, na=False)
                else:
                    condition_mask = df[source_col].str.contains(value, case=False, na=False)
            elif operator == 'equals':
                condition_mask = df[source_col] == value
            else:
                logger.warning(f"Unknown operator: {operator}")
                continue
            
            mask = mask | condition_mask
            logger.info(f"Filter: {source_col} {operator} '{value}' → {condition_mask.sum()} records")
        
        # Exclude matching records
        filtered_df = df[~mask].copy()
        
        filtered_count = original_count - len(filtered_df)
        logger.info(f"Filtered out {filtered_count} records ({filtered_count/original_count*100:.1f}%)")
        logger.info(f"Remaining records: {len(filtered_df)}")
        
        return filtered_df
    
    def _map_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Map source columns to target columns."""
        source_to_target = self.mapping['source_to_target']
        
        # Create mapping with actual source column names
        column_map = {}
        for source_key, target in source_to_target.items():
            # Find actual column in df (case-insensitive match)
            matching_cols = [col for col in df.columns if col.lower() == source_key.lower()]
            if matching_cols:
                column_map[matching_cols[0]] = target
            else:
                logger.warning(f"Source column '{source_key}' not found in data")
        
        # Rename columns
        df_mapped = df.rename(columns=column_map)
        
        # Add missing target columns with default values
        for target_col in self.mapping['target_columns']:
            if target_col not in df_mapped.columns:
                df_mapped[target_col] = None
        
        return df_mapped
    
    def _calculate_xy_coordinates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate X/Y coordinates for visual display."""
        calc_fields = self.mapping.get('calculated_fields', {})
        
        # slot_location_x = (slot_column - 1) * slot_width
        if 'slot_location_x' in calc_fields:
            if 'slot_column' in df.columns and 'slot_width' in df.columns:
                df['slot_location_x'] = (df['slot_column'] - 1) * df['slot_width']
                logger.info("Calculated slot_location_x coordinates")
            else:
                logger.warning("Cannot calculate slot_location_x: missing slot_column or slot_width")
        
        # slot_location_y = (slot_row - 1) * slot_height
        if 'slot_location_y' in calc_fields:
            if 'slot_row' in df.columns and 'slot_height' in df.columns:
                df['slot_location_y'] = (df['slot_row'] - 1) * df['slot_height']
                logger.info("Calculated slot_location_y coordinates")
            else:
                logger.warning("Cannot calculate slot_location_y: missing slot_row or slot_height")
        
        # slot_number = concat(module_index, '_', slot_index)
        if 'slot_number' in calc_fields:
            if 'module_index' in df.columns and 'slot_index' in df.columns:
                df['slot_number'] = df['module_index'].astype(str) + '_' + df['slot_index'].astype(str)
                logger.info("Calculated slot_number identifiers")
        
        return df
    
    def _apply_transformations(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply field transformations."""
        transformations = self.mapping.get('transformations', {})
        
        for field, config in transformations.items():
            transform_type = config.get('type')
            
            if transform_type == 'default_value':
                value = config.get('value')
                if field not in df.columns or df[field].isna().all():
                    df[field] = value
                    logger.info(f"Set default value for {field}: {value}")
        
        return df
    
    def _extract_machine_name(self, text: str) -> str:
        """Extract clean machine name from 'Vending Machine "S4MATIC0101"' format."""
        import re
        match = re.search(r'"([^"]+)"', text)
        if match:
            return match.group(1)
        return text
    
    def _prepare_source_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare source data with proper column structure."""
        # Extract clean machine names
        if 'Text' in df.columns:
            df['Machine'] = df['Text'].apply(self._extract_machine_name)
        
        # Map Oude Tabel columns to expected source names
        oude_tabel_mapping = {
            'Text': 'Machine',
            'Unit_type': 'Module Type',
            'Positie': 'Module Index',
            'Logical': 'Bin Index',
            'Bin_type': 'Bin Type'
        }
        
        df = df.rename(columns=oude_tabel_mapping)
        
        # Add missing columns that need to be derived
        # For now, set placeholder values - these may need to be enriched
        if 'Row' not in df.columns:
            df['Row'] = 1  # Default to row 1 - may need calculation
        if 'Column' not in df.columns:
            df['Column'] = df['Bin Index']  # Use logical as column for now
        if 'Width' not in df.columns:
            df['Width'] = 150  # Default width - should be from bin type lookup
        if 'Height' not in df.columns:
            df['Height'] = 70  # Default height - should be from bin type lookup
        if 'Depth' not in df.columns:
            df['Depth'] = 40  # Default depth
        
        return df
    
    def transform(self, source_file: Path) -> pd.DataFrame:
        """
        Execute complete transformation pipeline.
        
        Args:
            source_file: Path to Oude Tabel Excel file
            
        Returns:
            DataFrame with Tello_In_Spot_Slot format
        """
        logger.info(f"Starting vending config transformation: {source_file}")
        
        # Load source data
        df = pd.read_excel(source_file)
        logger.info(f"Loaded {len(df)} records from source")
        
        # Prepare source data
        df = self._prepare_source_data(df)
        
        # Apply S4M filters
        df = self._apply_filters(df)
        
        # Map columns
        df = self._map_columns(df)
        
        # Calculate X/Y coordinates
        df = self._calculate_xy_coordinates(df)
        
        # Apply transformations
        df = self._apply_transformations(df)
        
        # Select only target columns in correct order
        target_cols = self.mapping['target_columns']
        available_cols = [col for col in target_cols if col in df.columns]
        df_final = df[available_cols].copy()
        
        logger.info(f"Transformation complete: {len(df_final)} records, {len(available_cols)} columns")
        
        return df_final
    
    def save_output(self, df: pd.DataFrame, output_file: Path):
        """Save transformed data to Excel."""
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        df.to_excel(output_file, index=False, sheet_name='Tello_In_Spot_Slot')
        logger.info(f"Saved output to: {output_file}")
        
        # Generate summary
        summary = {
            "total_records": len(df),
            "total_machines": df['spot_name'].nunique() if 'spot_name' in df.columns else 0,
            "total_modules": df['module_index'].nunique() if 'module_index' in df.columns else 0,
            "total_slot_types": df['slot_type'].nunique() if 'slot_type' in df.columns else 0,
            "columns": df.columns.tolist()
        }
        
        summary_file = output_file.parent / f"{output_file.stem}_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"Saved summary to: {summary_file}")
        
        return summary
