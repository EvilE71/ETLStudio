"""
Transformation Engine - Execute ETL transformations
"""

import pandas as pd
from typing import Dict, Any, Callable
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class TransformationEngine:
    """Executes data transformations based on template configurations"""
    
    def __init__(self):
        self.transformations: Dict[str, Callable] = {
            'parse_date': self._parse_date,
            'to_number': self._to_number,
            'to_uppercase': self._to_uppercase,
            'to_lowercase': self._to_lowercase,
            'trim': self._trim,
            'replace': self._replace,
            'concat': self._concat,
            'split': self._split
        }
    
    def transform(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """
        Apply transformations to DataFrame based on configuration
        
        Args:
            df: Input DataFrame
            config: Transformation configuration
            
        Returns:
            Transformed DataFrame
        """
        result = df.copy()
        
        for col_config in config.get('columns', []):
            source_col = col_config['source']
            target_col = col_config.get('target', source_col)
            transformation = col_config.get('transformation')
            
            if transformation and transformation in self.transformations:
                try:
                    transform_func = self.transformations[transformation]
                    result[target_col] = transform_func(
                        result[source_col],
                        col_config.get('params', {})
                    )
                    logger.info(f"Applied {transformation} to {source_col} -> {target_col}")
                except Exception as e:
                    logger.error(f"Transformation failed for {source_col}: {str(e)}")
                    raise
            elif source_col != target_col:
                result[target_col] = result[source_col]
        
        return result
    
    # Transformation functions
    def _parse_date(self, series: pd.Series, params: Dict[str, Any]) -> pd.Series:
        """Parse string to datetime"""
        format_str = params.get('format', None)
        return pd.to_datetime(series, format=format_str, errors='coerce')
    
    def _to_number(self, series: pd.Series, params: Dict[str, Any]) -> pd.Series:
        """Convert to numeric"""
        return pd.to_numeric(series, errors='coerce')
    
    def _to_uppercase(self, series: pd.Series, params: Dict[str, Any]) -> pd.Series:
        """Convert to uppercase"""
        return series.astype(str).str.upper()
    
    def _to_lowercase(self, series: pd.Series, params: Dict[str, Any]) -> pd.Series:
        """Convert to lowercase"""
        return series.astype(str).str.lower()
    
    def _trim(self, series: pd.Series, params: Dict[str, Any]) -> pd.Series:
        """Trim whitespace"""
        return series.astype(str).str.strip()
    
    def _replace(self, series: pd.Series, params: Dict[str, Any]) -> pd.Series:
        """Replace values"""
        old_value = params.get('old', '')
        new_value = params.get('new', '')
        return series.astype(str).str.replace(old_value, new_value)
    
    def _concat(self, series: pd.Series, params: Dict[str, Any]) -> pd.Series:
        """Concatenate with other columns (not implemented in this simple version)"""
        return series
    
    def _split(self, series: pd.Series, params: Dict[str, Any]) -> pd.Series:
        """Split string by delimiter"""
        delimiter = params.get('delimiter', ',')
        index = params.get('index', 0)
        return series.astype(str).str.split(delimiter).str[index]
