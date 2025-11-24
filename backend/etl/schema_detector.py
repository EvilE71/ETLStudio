"""
Schema Detector
Analyzes Excel/CSV files and generates database schemas
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
import re


class SchemaDetector:
    """Detect schema from Excel/CSV files"""
    
    def analyze_file(self, filepath: Path) -> Dict[str, Any]:
        """
        Analyze file and generate schema
        
        Returns:
            {
                "file_name": "Gebruikers.xlsx",
                "sheet_name": "Sheet1",
                "row_count": 13313,
                "column_count": 30,
                "schema": {...},
                "sample_data": [...]
            }
        """
        filepath = Path(filepath)
        
        # Read file
        if filepath.suffix == '.csv':
            df = pd.read_csv(filepath)
            sheet_name = None
        else:
            df = pd.read_excel(filepath)
            sheet_name = "Sheet1"
        
        # Generate schema
        schema = self._generate_schema(df, filepath.stem)
        
        # Get sample data
        sample_data = df.head(5).to_dict('records')
        
        return {
            "file_name": filepath.name,
            "sheet_name": sheet_name,
            "row_count": len(df),
            "column_count": len(df.columns),
            "schema": schema,
            "sample_data": sample_data,
            "analyzed_at": datetime.now().isoformat()
        }
    
    def _generate_schema(self, df: pd.DataFrame, base_name: str) -> Dict[str, Any]:
        """Generate database schema from DataFrame"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        table_name = f"raw_{self._sanitize_name(base_name)}_{timestamp}"
        
        columns = []
        for col in df.columns:
            col_info = self._analyze_column(df[col], col)
            columns.append(col_info)
        
        return {
            "table_name": table_name,
            "columns": columns,
            "row_count": len(df)
        }
    
    def _analyze_column(self, series: pd.Series, original_name: str) -> Dict[str, Any]:
        """Analyze single column and determine type"""
        
        # Basic stats
        null_count = series.isna().sum()
        unique_count = series.nunique()
        
        # Detect SQL type
        sql_type = self._detect_sql_type(series)
        
        # Sample values (non-null)
        sample_values = series.dropna().head(3).tolist()
        
        # Detect patterns
        patterns = self._detect_patterns(series)
        
        return {
            "name": self._sanitize_name(original_name),
            "original_name": original_name,
            "type": sql_type,
            "nullable": null_count > 0,
            "null_count": int(null_count),
            "unique_count": int(unique_count),
            "sample_values": sample_values,
            "patterns": patterns
        }
    
    def _detect_sql_type(self, series: pd.Series) -> str:
        """Detect appropriate SQL type for column"""
        
        # Remove nulls for type detection
        non_null = series.dropna()
        
        if len(non_null) == 0:
            return "TEXT"
        
        # Check pandas dtype first
        if pd.api.types.is_integer_dtype(series):
            return "INTEGER"
        
        if pd.api.types.is_float_dtype(series):
            return "REAL"
        
        if pd.api.types.is_datetime64_any_dtype(series):
            return "TIMESTAMP"
        
        if pd.api.types.is_bool_dtype(series):
            return "BOOLEAN"
        
        # For object/string types, analyze content
        if pd.api.types.is_object_dtype(series):
            # Check if all values are numbers (stored as strings)
            try:
                pd.to_numeric(non_null)
                return "REAL"
            except:
                pass
            
            # Check max length for VARCHAR vs TEXT
            max_len = non_null.astype(str).str.len().max()
            if max_len <= 50:
                return f"VARCHAR(50)"
            elif max_len <= 255:
                return f"VARCHAR(255)"
            else:
                return "TEXT"
        
        return "TEXT"
    
    def _detect_patterns(self, series: pd.Series) -> Dict[str, Any]:
        """Detect common patterns in data"""
        
        patterns = {}
        non_null = series.dropna().astype(str)
        
        if len(non_null) == 0:
            return patterns
        
        # Email pattern
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        email_matches = non_null.str.match(email_pattern).sum()
        if email_matches > len(non_null) * 0.8:
            patterns['email'] = True
        
        # Date pattern (various formats)
        date_patterns = [
            r'^\d{4}-\d{2}-\d{2}',  # 2025-11-23
            r'^\d{2}/\d{2}/\d{4}',  # 23/11/2025
            r'^\d{2}-\d{2}-\d{4}',  # 23-11-2025
        ]
        for pattern in date_patterns:
            if non_null.str.match(pattern).sum() > len(non_null) * 0.8:
                patterns['date'] = True
                break
        
        # Badge code pattern (6 digits)
        if non_null.str.match(r'^\d{6}$').sum() > len(non_null) * 0.8:
            patterns['badge_code'] = True
        
        # Delimiter detection (for splitting later)
        for delimiter in [' - ', ' / ', ';', ',']:
            if non_null.str.contains(re.escape(delimiter), regex=True).sum() > len(non_null) * 0.8:
                patterns['delimiter'] = delimiter
                # Count parts
                parts_count = non_null.str.split(re.escape(delimiter)).str.len().mode()[0]
                patterns['delimiter_parts'] = int(parts_count)
                break
        
        return patterns
    
    def _sanitize_name(self, name: str) -> str:
        """Convert to SQL-safe name"""
        name = re.sub(r'[^\w\s-]', '', str(name))
        name = re.sub(r'[-\s]+', '_', name)
        return name.lower()
