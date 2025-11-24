"""
User Data Quality Analyzer
Detects data quality issues in VDP user exports for S4M validation
"""

import pandas as pd
from pathlib import Path
from collections import Counter
import re

class UserDataQualityAnalyzer:
    """Analyzes user data for quality issues"""
    
    def __init__(self):
        self.issues = []
        self.warnings = []
        self.stats = {}
    
    def analyze(self, df: pd.DataFrame) -> dict:
        """
        Analyze user data for quality issues
        
        Returns dict with:
        - issues: Critical problems that block import
        - warnings: Data concerns that need review
        - stats: Overall data statistics
        """
        print('='*80)
        print('USER DATA QUALITY ANALYSIS')
        print('='*80)
        
        # Reset
        self.issues = []
        self.warnings = []
        self.stats = {
            'total_users': len(df),
            'columns': list(df.columns)
        }
        
        # Run all checks
        self._check_duplicate_badges(df)
        self._check_duplicate_identifiers(df)
        self._check_missing_required_fields(df)
        self._check_data_formats(df)
        self._check_inactive_users(df)
        self._check_suspicious_patterns(df)
        
        return {
            'issues': self.issues,
            'warnings': self.warnings,
            'stats': self.stats
        }
    
    def _check_duplicate_badges(self, df: pd.DataFrame):
        """Check for duplicate badge codes"""
        print('\n🔍 Checking for duplicate badge codes...')
        
        # Try to find badge column
        badge_col = None
        for col in df.columns:
            if 'badge' in col.lower() or 'code' in col.lower():
                badge_col = col
                break
        
        if not badge_col:
            self.warnings.append({
                'type': 'missing_column',
                'severity': 'warning',
                'message': 'Could not find badge code column'
            })
            return
        
        # Find duplicates
        badge_counts = df[badge_col].value_counts()
        duplicates = badge_counts[badge_counts > 1]
        
        if len(duplicates) > 0:
            self.issues.append({
                'type': 'duplicate_badges',
                'severity': 'critical',
                'count': len(duplicates),
                'message': f'Found {len(duplicates)} duplicate badge codes',
                'examples': list(duplicates.head(10).index),
                'action_required': 'S4M must verify which users are correct'
            })
            print(f'  ❌ CRITICAL: {len(duplicates)} duplicate badge codes found')
        else:
            print(f'  ✓ No duplicate badge codes')
        
        self.stats['duplicate_badges'] = len(duplicates)
    
    def _check_duplicate_identifiers(self, df: pd.DataFrame):
        """Check for duplicate user identifiers"""
        print('\n🔍 Checking for duplicate user identifiers...')
        
        # Try to find identifier column
        id_col = None
        for col in df.columns:
            if 'identifier' in col.lower() or 'user_id' in col.lower():
                id_col = col
                break
        
        if not id_col:
            self.warnings.append({
                'type': 'missing_column',
                'severity': 'warning',
                'message': 'Could not find user identifier column'
            })
            return
        
        # Find duplicates (excluding empty values)
        valid_ids = df[id_col].dropna()
        id_counts = valid_ids.value_counts()
        duplicates = id_counts[id_counts > 1]
        
        if len(duplicates) > 0:
            self.issues.append({
                'type': 'duplicate_identifiers',
                'severity': 'critical',
                'count': len(duplicates),
                'message': f'Found {len(duplicates)} duplicate user identifiers',
                'examples': list(duplicates.head(10).index)
            })
            print(f'  ❌ CRITICAL: {len(duplicates)} duplicate user identifiers')
        else:
            print(f'  ✓ No duplicate user identifiers')
    
    def _check_missing_required_fields(self, df: pd.DataFrame):
        """Check for missing required fields"""
        print('\n🔍 Checking for missing required fields...')
        
        # Common required fields
        required_patterns = ['badge', 'identifier', 'name', 'naam']
        
        for pattern in required_patterns:
            matching_cols = [col for col in df.columns if pattern in col.lower()]
            
            for col in matching_cols:
                null_count = df[col].isnull().sum()
                null_pct = (null_count / len(df)) * 100
                
                if null_count > 0:
                    severity = 'critical' if null_pct > 10 else 'warning'
                    
                    issue = {
                        'type': 'missing_data',
                        'severity': severity,
                        'column': col,
                        'count': int(null_count),
                        'percentage': f'{null_pct:.1f}%',
                        'message': f'{col}: {null_count} missing values ({null_pct:.1f}%)'
                    }
                    
                    if severity == 'critical':
                        self.issues.append(issue)
                        print(f'  ❌ {issue["message"]}')
                    else:
                        self.warnings.append(issue)
                        print(f'  ⚠ {issue["message"]}')
    
    def _check_data_formats(self, df: pd.DataFrame):
        """Check data format validity"""
        print('\n🔍 Checking data formats...')
        
        # Email validation if email column exists
        email_cols = [col for col in df.columns if 'email' in col.lower() or 'mail' in col.lower()]
        
        for col in email_cols:
            invalid_emails = df[df[col].notna() & ~df[col].str.contains('@', na=False)]
            
            if len(invalid_emails) > 0:
                self.warnings.append({
                    'type': 'invalid_format',
                    'severity': 'warning',
                    'column': col,
                    'count': len(invalid_emails),
                    'message': f'{len(invalid_emails)} invalid email formats in {col}'
                })
                print(f'  ⚠ {len(invalid_emails)} invalid emails')
    
    def _check_inactive_users(self, df: pd.DataFrame):
        """Check for inactive/disabled users"""
        print('\n🔍 Checking for inactive users...')
        
        # Look for status or active columns
        status_cols = [col for col in df.columns if 'status' in col.lower() or 'active' in col.lower() or 'actief' in col.lower()]
        
        for col in status_cols:
            inactive_count = df[df[col].astype(str).str.contains('inactief|inactive|disabled', case=False, na=False)]
            
            if len(inactive_count) > 0:
                self.warnings.append({
                    'type': 'inactive_users',
                    'severity': 'info',
                    'count': len(inactive_count),
                    'message': f'Found {len(inactive_count)} inactive users - should these be excluded from import?'
                })
                print(f'  ℹ {len(inactive_count)} inactive users found')
    
    def _check_suspicious_patterns(self, df: pd.DataFrame):
        """Check for suspicious data patterns"""
        print('\n🔍 Checking for suspicious patterns...')
        
        # Look for test users
        name_cols = [col for col in df.columns if 'naam' in col.lower() or 'name' in col.lower()]
        
        for col in name_cols:
            test_users = df[df[col].astype(str).str.contains('test|demo|temp|xxx', case=False, na=False)]
            
            if len(test_users) > 0:
                self.warnings.append({
                    'type': 'test_data',
                    'severity': 'warning',
                    'count': len(test_users),
                    'message': f'Found {len(test_users)} potential test users (names contain "test", "demo", etc.)',
                    'action_required': 'Review if these should be excluded'
                })
                print(f'  ⚠ {len(test_users)} potential test users')
    
    def print_summary(self, analysis_result: dict):
        """Print formatted summary of analysis"""
        print('\n' + '='*80)
        print('ANALYSIS SUMMARY')
        print('='*80)
        
        print(f'\nTotal Users: {analysis_result["stats"]["total_users"]}')
        
        # Critical issues
        critical_issues = [i for i in analysis_result['issues'] if i['severity'] == 'critical']
        if critical_issues:
            print(f'\n❌ CRITICAL ISSUES: {len(critical_issues)}')
            for issue in critical_issues:
                print(f'  - {issue["message"]}')
                if 'action_required' in issue:
                    print(f'    → {issue["action_required"]}')
        else:
            print('\n✓ No critical issues found')
        
        # Warnings
        if analysis_result['warnings']:
            print(f'\n⚠ WARNINGS: {len(analysis_result["warnings"])}')
            for warning in analysis_result['warnings'][:10]:  # Show first 10
                print(f'  - {warning["message"]}')
        
        print('\n' + '='*80)
        
        if critical_issues:
            print('\n⚠ ACTION REQUIRED:')
            print('Critical issues must be resolved before import.')
            print('S4M should review and correct the data in VDP or provide override rules.')
        else:
            print('\n✓ Data quality is acceptable for import')
            if analysis_result['warnings']:
                print('  (Review warnings for potential improvements)')
        
        print('='*80)


def main():
    """Analyze users data from VDPFiles"""
    vdp_folder = Path('VDPFiles/tata')
    
    # Find users file
    user_files = list(vdp_folder.glob('*[Gg]ebruiker*.xlsx'))
    
    if not user_files:
        print('❌ No user file found in VDPFiles/tata/')
        print('\nPlease download users from VDP:')
        print('  1. Go to VDP → Administratie → Gebruikers')
        print('  2. Click "Exporteren naar Excel"')
        print('  3. Save to VDPFiles/tata/ folder')
        return
    
    user_file = user_files[0]
    print(f'Analyzing: {user_file.name}\n')
    
    # Read data
    df = pd.read_excel(user_file)
    
    print(f'Loaded {len(df)} users with {len(df.columns)} columns')
    print(f'Columns: {", ".join(df.columns)}\n')
    
    # Analyze
    analyzer = UserDataQualityAnalyzer()
    result = analyzer.analyze(df)
    analyzer.print_summary(result)
    
    # Save report
    report_path = Path('data/clients/tata/user_data_quality_report.json')
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    import json
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f'\n📄 Detailed report saved to: {report_path}')


if __name__ == '__main__':
    main()
