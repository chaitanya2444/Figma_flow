"""
Progress tracking for PDF generation
"""
from typing import Dict
import time

class ProgressTracker:
    _progress: Dict[str, Dict] = {}
    
    @classmethod
    def start_progress(cls, project_id: str, total_steps: int = 5):
        """Start tracking progress for a project"""
        cls._progress[project_id] = {
            'current_step': 0,
            'total_steps': total_steps,
            'percentage': 0,
            'status': 'Starting...',
            'started_at': time.time()
        }
    
    @classmethod
    def update_progress(cls, project_id: str, step: int, status: str):
        """Update progress for a project"""
        if project_id in cls._progress:
            cls._progress[project_id]['current_step'] = step
            cls._progress[project_id]['percentage'] = int((step / cls._progress[project_id]['total_steps']) * 100)
            cls._progress[project_id]['status'] = status
    
    @classmethod
    def complete_progress(cls, project_id: str):
        """Mark progress as complete"""
        if project_id in cls._progress:
            cls._progress[project_id]['current_step'] = cls._progress[project_id]['total_steps']
            cls._progress[project_id]['percentage'] = 100
            cls._progress[project_id]['status'] = 'Completed'
    
    @classmethod
    def get_progress(cls, project_id: str) -> Dict:
        """Get current progress for a project"""
        return cls._progress.get(project_id, {
            'current_step': 0,
            'total_steps': 5,
            'percentage': 0,
            'status': 'Not started',
            'started_at': time.time()
        })
    
    @classmethod
    def cleanup_progress(cls, project_id: str):
        """Clean up progress data"""
        if project_id in cls._progress:
            del cls._progress[project_id]