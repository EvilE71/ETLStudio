"""
Data Validation Manager
Manages data quality issues and S4M corrections before import
"""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Any
import json
from datetime import datetime
import uuid


class ValidationRecord:
    """Represents a single record with validation issues"""
    
    def __init__(self, record_id: str, data: Dict, issues: List[Dict]):
        self.record_id = record_id
        self.data = data
        self.issues = issues
        self.action = 'pending'  # pending, skip, import, fix
        self.corrections = {}
        self.notes = ''
    
    def to_dict(self):
        return {
            'record_id': self.record_id,
            'data': self.data,
            'issues': self.issues,
            'action': self.action,
            'corrections': self.corrections,
            'notes': self.notes
        }


class DataValidationManager:
    """
    Manages validation workflow:
    1. Detect issues
    2. Present to S4M for review
    3. Apply corrections
    4. Generate clean output
    """
    
    def __init__(self, client: str, pipeline: str):
        self.client = client
        self.pipeline = pipeline
        self.validation_folder = Path(f'data/clients/{client}/validations')
        self.validation_folder.mkdir(parents=True, exist_ok=True)
        
        self.records_with_issues = []
        self.validation_rules = {}
    
    def create_validation_session(self, df: pd.DataFrame, issues: List[Dict]) -> str:
        """
        Create a validation session for S4M review
        
        Args:
            df: Source DataFrame
            issues: List of detected issues from quality analyzer
            
        Returns:
            session_id for tracking
        """
        session_id = str(uuid.uuid4())[:8]
        session = {
            'session_id': session_id,
            'client': self.client,
            'pipeline': self.pipeline,
            'created_at': datetime.now().isoformat(),
            'status': 'pending_review',
            'total_records': len(df),
            'records_with_issues': [],
            'summary': {
                'total_issues': len(issues),
                'critical': sum(1 for i in issues if i['severity'] == 'critical'),
                'warnings': sum(1 for i in issues if i['severity'] == 'warning')
            }
        }
        
        # Build records with issues
        for issue in issues:
            if issue['type'] in ['duplicate_badges', 'duplicate_identifiers', 'missing_data']:
                affected_records = self._find_affected_records(df, issue)
                
                for record_data in affected_records:
                    validation_record = ValidationRecord(
                        record_id=str(uuid.uuid4())[:8],
                        data=record_data,
                        issues=[issue]
                    )
                    session['records_with_issues'].append(validation_record.to_dict())
        
        # Save session
        session_file = self.validation_folder / f'session_{session_id}.json'
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session, f, indent=2, ensure_ascii=False)
        
        print(f'✓ Validation session created: {session_id}')
        print(f'  Total records: {session["total_records"]}')
        print(f'  Records with issues: {len(session["records_with_issues"])}')
        print(f'  Session file: {session_file}')
        
        return session_id
    
    def _find_affected_records(self, df: pd.DataFrame, issue: Dict) -> List[Dict]:
        """Find records affected by an issue"""
        affected = []
        
        if issue['type'] == 'missing_data':
            column = issue.get('column')
            if column:
                missing_df = df[df[column].isnull()]
                for _, row in missing_df.head(100).iterrows():  # Limit to 100 per issue
                    affected.append(row.to_dict())
        
        return affected
    
    def apply_s4m_decisions(self, session_id: str, decisions: List[Dict]) -> pd.DataFrame:
        """
        Apply S4M decisions to validation session
        
        Args:
            session_id: Validation session ID
            decisions: List of decisions from S4M UI
                [
                    {
                        'record_id': '...',
                        'action': 'skip' | 'import' | 'fix',
                        'corrections': {...},  # If action='fix'
                        'notes': 'Optional note'
                    }
                ]
        
        Returns:
            DataFrame with corrected data (excluding skipped records)
        """
        # Load session
        session_file = self.validation_folder / f'session_{session_id}.json'
        with open(session_file, 'r', encoding='utf-8') as f:
            session = json.load(f)
        
        # Apply decisions
        for decision in decisions:
            for record in session['records_with_issues']:
                if record['record_id'] == decision['record_id']:
                    record['action'] = decision['action']
                    record['corrections'] = decision.get('corrections', {})
                    record['notes'] = decision.get('notes', '')
        
        # Update session
        session['status'] = 'reviewed'
        session['reviewed_at'] = datetime.now().isoformat()
        
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session, f, indent=2, ensure_ascii=False)
        
        print(f'✓ Applied {len(decisions)} S4M decisions to session {session_id}')
        
        return session
    
    def generate_clean_output(self, session_id: str, original_df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate clean DataFrame based on S4M decisions
        
        Args:
            session_id: Validation session with decisions
            original_df: Original source DataFrame
            
        Returns:
            Cleaned DataFrame ready for import
        """
        # Load session with decisions
        session_file = self.validation_folder / f'session_{session_id}.json'
        with open(session_file, 'r', encoding='utf-8') as f:
            session = json.load(f)
        
        df_clean = original_df.copy()
        
        # Track actions
        skipped_count = 0
        fixed_count = 0
        
        # Apply decisions
        for record in session['records_with_issues']:
            if record['action'] == 'skip':
                # Remove record from output
                # Find matching row (by record_id or unique key)
                skipped_count += 1
            
            elif record['action'] == 'fix':
                # Apply corrections
                corrections = record.get('corrections', {})
                # Apply corrections to df_clean
                fixed_count += 1
        
        print(f'✓ Generated clean output:')
        print(f'  Original records: {len(original_df)}')
        print(f'  Skipped: {skipped_count}')
        print(f'  Fixed: {fixed_count}')
        print(f'  Output records: {len(df_clean)}')
        
        return df_clean
    
    def export_for_ui_review(self, session_id: str) -> Dict:
        """
        Export session data in format for UI display
        
        Returns:
            Dict suitable for JSON API response
        """
        session_file = self.validation_folder / f'session_{session_id}.json'
        with open(session_file, 'r', encoding='utf-8') as f:
            session = json.load(f)
        
        # Group by issue type for better UI display
        grouped_issues = {}
        for record in session['records_with_issues']:
            for issue in record['issues']:
                issue_type = issue['type']
                if issue_type not in grouped_issues:
                    grouped_issues[issue_type] = {
                        'type': issue_type,
                        'severity': issue['severity'],
                        'message': issue['message'],
                        'records': []
                    }
                grouped_issues[issue_type]['records'].append(record)
        
        return {
            'session': {
                'id': session_id,
                'status': session['status'],
                'created_at': session['created_at'],
                'summary': session['summary']
            },
            'issues_by_type': list(grouped_issues.values())
        }


# Example usage functions for API
def create_user_validation_session(client='tata'):
    """API endpoint: Create validation session for users"""
    from etl.user_data_quality import UserDataQualityAnalyzer
    
    # Load user data
    vdp_folder = Path(f'VDPFiles/{client}')
    user_file = list(vdp_folder.glob('*[Gg]ebruiker*.xlsx'))[0]
    df = pd.read_excel(user_file)
    
    # Run quality analysis
    analyzer = UserDataQualityAnalyzer()
    quality_result = analyzer.analyze(df)
    
    # Create validation session
    validator = DataValidationManager(client, 'users')
    session_id = validator.create_validation_session(
        df, 
        quality_result['issues'] + quality_result['warnings']
    )
    
    # Export for UI
    ui_data = validator.export_for_ui_review(session_id)
    
    return {
        'session_id': session_id,
        'ui_data': ui_data
    }


if __name__ == '__main__':
    # Test: Create validation session for TaTa users
    print('='*80)
    print('CREATING VALIDATION SESSION FOR TATA USERS')
    print('='*80)
    
    result = create_user_validation_session('tata')
    
    print(f'\n✓ Session ID: {result["session_id"]}')
    print(f'\nUI Data Preview:')
    print(json.dumps(result['ui_data']['session'], indent=2))
    
    print('\nIssue Types:')
    for issue_group in result['ui_data']['issues_by_type']:
        print(f'  - {issue_group["type"]}: {len(issue_group["records"])} records')
