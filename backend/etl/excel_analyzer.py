"""
Excel Analyzer - Analyze Excel file structure and content
"""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class ExcelAnalyzer:
    """Analyzes Excel files to extract structure and data patterns"""
    
    def analyze(self, filepath: Path) -> Dict[str, Any]:
        """
        Analyze an Excel file and return structure information
        
        Args:
            filepath: Path to Excel file
            
        Returns:
            Dictionary with analysis results including:
            - sheets: List of sheet names
            - columns: Column names and types per sheet
            - row_counts: Number of rows per sheet
            - data_samples: Sample data from each sheet
            - patterns: Detected data patterns
        """
        try:
            # Read Excel file
            if filepath.suffix == '.csv':
                df_dict = {'Sheet1': pd.read_csv(filepath)}
            else:
                df_dict = pd.read_excel(filepath, sheet_name=None)
            
            analysis = {
                'sheets': list(df_dict.keys()),
                'details': {}
            }
            
            # Analyze each sheet
            for sheet_name, df in df_dict.items():
                sheet_analysis = self._analyze_sheet(df, sheet_name)
                analysis['details'][sheet_name] = sheet_analysis
            
            logger.info(f"Analysis complete for {filepath.name}")
            return analysis
            
        except Exception as e:
            logger.error(f"Analysis failed for {filepath}: {str(e)}")
            raise
    
    def _analyze_sheet(self, df: pd.DataFrame, sheet_name: str) -> Dict[str, Any]:
        """Analyze a single sheet"""
        
        # Detect column types
        columns = []
        for col in df.columns:
            col_info = {
                'name': col,
                'dtype': str(df[col].dtype),
                'null_count': int(df[col].isnull().sum()),
                'unique_count': int(df[col].nunique()),
                'sample_values': df[col].dropna().head(5).tolist()
            }
            
            # Detect patterns
            if df[col].dtype == 'object':
                col_info['pattern'] = self._detect_string_pattern(df[col])
            elif pd.api.types.is_numeric_dtype(df[col]):
                col_info['stats'] = {
                    'min': float(df[col].min()) if not df[col].empty else None,
                    'max': float(df[col].max()) if not df[col].empty else None,
                    'mean': float(df[col].mean()) if not df[col].empty else None
                }
            
            columns.append(col_info)
        
        return {
            'row_count': len(df),
            'column_count': len(df.columns),
            'columns': columns,
            'has_header': True,  # Assume first row is header
            'sample_data': df.head(3).to_dict('records')
        }
    
    def _detect_string_pattern(self, series: pd.Series) -> str:
        """Detect common patterns in string data"""
        sample = series.dropna().astype(str).head(100)
        
        if sample.str.match(r'^\d{4}-\d{2}-\d{2}').all():
            return 'date_iso'
        elif sample.str.match(r'^\d+$').all():
            return 'numeric_string'
        elif sample.str.match(r'^[A-Z0-9]+$').all():
            return 'code_uppercase'
        elif sample.str.contains('@').any():
            return 'email'
        else:
            return 'text'
