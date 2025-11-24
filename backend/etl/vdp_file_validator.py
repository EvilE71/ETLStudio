"""
VDP File Validator - Validates input files before ETL processing
"""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Any, Tuple
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class VDPFileValidator:
    """Validates VDP/OctoParse input files for completeness and structure"""
    
    def __init__(self, vdp_folder: Path, client_name: str = None):
        self.vdp_folder = vdp_folder
        self.client_name = client_name
        self.required_files = {}  # Will be auto-detected from first successful run
        self.file_signatures = {}  # Expected columns per file
    
    def scan_and_register(self) -> Dict[str, Any]:
        """
        Scan VDPFiles folder and register all files with their structure
        This creates the baseline for future validation
        
        Returns:
            Dictionary with file inventory and structure details
        """
        inventory = {
            'scan_date': datetime.now().isoformat(),
            'files': []
        }
        
        for filepath in self.vdp_folder.glob('*.xlsx'):
            try:
                file_info = self._analyze_file(filepath)
                inventory['files'].append(file_info)
                logger.info(f"Registered: {filepath.name}")
            except Exception as e:
                logger.error(f"Failed to register {filepath.name}: {str(e)}")
        
        for filepath in self.vdp_folder.glob('*.csv'):
            try:
                file_info = self._analyze_csv(filepath)
                inventory['files'].append(file_info)
                logger.info(f"Registered: {filepath.name}")
            except Exception as e:
                logger.error(f"Failed to register {filepath.name}: {str(e)}")
        
        return inventory
    
    def _analyze_file(self, filepath: Path) -> Dict[str, Any]:
        """Analyze Excel file structure"""
        xl = pd.ExcelFile(filepath)
        
        sheets = []
        for sheet_name in xl.sheet_names:
            df = pd.read_excel(xl, sheet_name=sheet_name, nrows=5)
            
            sheets.append({
                'name': sheet_name,
                'columns': list(df.columns),
                'column_count': len(df.columns),
                'sample_row_count': len(df)
            })
        
        # Get full row count from first sheet
        df_full = pd.read_excel(xl, sheet_name=xl.sheet_names[0])
        
        return {
            'filename': filepath.name,
            'type': 'excel',
            'size_mb': filepath.stat().st_size / (1024 * 1024),
            'modified': datetime.fromtimestamp(filepath.stat().st_mtime).isoformat(),
            'sheets': sheets,
            'sheet_count': len(sheets),
            'total_rows_first_sheet': len(df_full)
        }
    
    def _analyze_csv(self, filepath: Path) -> Dict[str, Any]:
        """Analyze CSV file structure"""
        df = pd.read_csv(filepath, nrows=5)
        df_full = pd.read_csv(filepath)
        
        return {
            'filename': filepath.name,
            'type': 'csv',
            'size_mb': filepath.stat().st_size / (1024 * 1024),
            'modified': datetime.fromtimestamp(filepath.stat().st_mtime).isoformat(),
            'columns': list(df.columns),
            'column_count': len(df.columns),
            'total_rows': len(df_full)
        }
    
    def validate(self, expected_inventory: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate current VDPFiles against expected inventory
        
        Args:
            expected_inventory: Previously registered file inventory
            
        Returns:
            Tuple of (is_valid, list_of_issues)
        """
        issues = []
        
        expected_files = {f['filename'] for f in expected_inventory['files']}
        current_files = {f.name for f in self.vdp_folder.glob('*.*') if f.suffix in ['.xlsx', '.csv']}
        
        # Check for missing files
        missing = expected_files - current_files
        if missing:
            issues.append(f"Missing files: {', '.join(missing)}")
        
        # Check for unexpected files
        unexpected = current_files - expected_files
        if unexpected:
            issues.append(f"Unexpected files: {', '.join(unexpected)}")
        
        # Validate structure of existing files
        for file_info in expected_inventory['files']:
            filepath = self.vdp_folder / file_info['filename']
            
            if not filepath.exists():
                continue
            
            try:
                if file_info['type'] == 'excel':
                    current_info = self._analyze_file(filepath)
                    
                    # Check sheet count
                    if current_info['sheet_count'] != file_info['sheet_count']:
                        issues.append(
                            f"{file_info['filename']}: Expected {file_info['sheet_count']} sheets, "
                            f"found {current_info['sheet_count']}"
                        )
                    
                    # Check column structure per sheet
                    for expected_sheet in file_info['sheets']:
                        current_sheet = next(
                            (s for s in current_info['sheets'] if s['name'] == expected_sheet['name']),
                            None
                        )
                        
                        if not current_sheet:
                            issues.append(f"{file_info['filename']}: Missing sheet '{expected_sheet['name']}'")
                            continue
                        
                        if current_sheet['columns'] != expected_sheet['columns']:
                            issues.append(
                                f"{file_info['filename']}/{expected_sheet['name']}: Column structure changed"
                            )
                
                elif file_info['type'] == 'csv':
                    current_info = self._analyze_csv(filepath)
                    
                    if current_info['columns'] != file_info['columns']:
                        issues.append(f"{file_info['filename']}: Column structure changed")
            
            except Exception as e:
                issues.append(f"{file_info['filename']}: Validation error - {str(e)}")
        
        is_valid = len(issues) == 0
        
        if is_valid:
            logger.info("✓ Validation passed: All files present and valid")
        else:
            logger.warning(f"✗ Validation failed: {len(issues)} issue(s) found")
            for issue in issues:
                logger.warning(f"  - {issue}")
        
        return is_valid, issues
    
    def get_file_purpose_hints(self, filename: str) -> str:
        """Guess the purpose of a file based on naming patterns"""
        name_lower = filename.lower()
        
        if 'product' in name_lower or 'ean' in name_lower:
            return 'Products/EAN master data'
        elif 'apparaat' in name_lower or 'equipment' in name_lower:
            return 'Equipment/Apparaten data'
        elif 'tag' in name_lower or 'rfid' in name_lower:
            return 'RFID Tag data'
        elif 'certificat' in name_lower or 'certificate' in name_lower:
            return 'Certificate data'
        elif 'stock' in name_lower or 'voorraad' in name_lower or 'slot' in name_lower:
            return 'Stock/Inventory data'
        elif 'question' in name_lower or 'vragenlijst' in name_lower:
            return 'Questionnaire data'
        elif 'user' in name_lower or 'gebruiker' in name_lower:
            return 'User data'
        else:
            return 'Unknown purpose'
