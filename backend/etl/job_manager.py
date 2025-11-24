"""
Job Manager - Manage ETL job lifecycle
"""

import uuid
from datetime import datetime
from typing import Dict, Any
from pathlib import Path
import logging
import json

logger = logging.getLogger(__name__)


class JobManager:
    """Manages ETL jobs - creation, execution, and status tracking"""
    
    def __init__(self):
        self.jobs: Dict[str, Dict[str, Any]] = {}
        self.job_storage = Path('../data/jobs')
        self.job_storage.mkdir(parents=True, exist_ok=True)
    
    def create_job(self, config: Dict[str, Any]) -> str:
        """
        Create a new ETL job
        
        Args:
            config: Job configuration including source, template, transformations
            
        Returns:
            Job ID
        """
        job_id = str(uuid.uuid4())
        
        job = {
            'id': job_id,
            'status': 'created',
            'config': config,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'result': None,
            'error': None
        }
        
        self.jobs[job_id] = job
        self._save_job(job_id)
        
        logger.info(f"Job created: {job_id}")
        return job_id
    
    def get_status(self, job_id: str) -> Dict[str, Any]:
        """Get job status"""
        if job_id not in self.jobs:
            self._load_job(job_id)
        
        if job_id not in self.jobs:
            raise ValueError(f"Job {job_id} not found")
        
        return self.jobs[job_id]
    
    def execute(self, job_id: str) -> Dict[str, Any]:
        """
        Execute an ETL job
        
        Args:
            job_id: Job ID to execute
            
        Returns:
            Execution result
        """
        job = self.get_status(job_id)
        
        try:
            job['status'] = 'running'
            job['updated_at'] = datetime.now().isoformat()
            self._save_job(job_id)
            
            # TODO: Implement actual ETL execution
            # This is a placeholder for the actual transformation logic
            result = {
                'status': 'success',
                'rows_processed': 0,
                'output_file': None,
                'execution_time': 0
            }
            
            job['status'] = 'completed'
            job['result'] = result
            job['updated_at'] = datetime.now().isoformat()
            
        except Exception as e:
            logger.error(f"Job execution failed: {str(e)}")
            job['status'] = 'failed'
            job['error'] = str(e)
            job['updated_at'] = datetime.now().isoformat()
            raise
        
        finally:
            self._save_job(job_id)
        
        return job
    
    def _save_job(self, job_id: str) -> None:
        """Save job to disk"""
        job_file = self.job_storage / f"{job_id}.json"
        with open(job_file, 'w', encoding='utf-8') as f:
            json.dump(self.jobs[job_id], f, indent=2, ensure_ascii=False)
    
    def _load_job(self, job_id: str) -> None:
        """Load job from disk"""
        job_file = self.job_storage / f"{job_id}.json"
        if job_file.exists():
            with open(job_file, 'r', encoding='utf-8') as f:
                self.jobs[job_id] = json.load(f)
