"""
JSON export and management for workout data
Handles real-time JSON generation and export
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

from .logger import LoggerMixin


class JSONManager(LoggerMixin):
    """
    Manages JSON export for workout analysis.
    Supports both file-based and in-memory operations.
    """
    
    def __init__(self, auto_save: bool = True):
        """
        Initialize JSON manager.
        
        Args:
            auto_save: Whether to auto-save to file
        """
        self.auto_save = auto_save
        self.current_data = {}
        self.logger.info(f"JSONManager initialized (auto_save={auto_save})")
    
    def create_report(
        self,
        summary: Dict[str, Any],
        reps: list,
        recommendations: list,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a complete workout report.
        
        Args:
            summary: Summary statistics
            reps: List of rep data
            recommendations: List of recommendations
            metadata: Optional metadata
            
        Returns:
            Complete report dictionary
        """
        self.logger.debug(f"Creating report with {len(reps)} reps")
        
        report = {
            'summary': summary,
            'reps': reps,
            'recommendations': recommendations,
        }
        
        if metadata:
            report['metadata'] = metadata
        else:
            report['metadata'] = {
                'processed_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            }
        
        self.current_data = report
        self.logger.info(f"Report created successfully")
        
        return report
    
    def add_rep(self, rep_data: Dict[str, Any]) -> None:
        """
        Add a rep to the current report (real-time update).
        
        Args:
            rep_data: Data for the rep
        """
        if 'reps' not in self.current_data:
            self.current_data['reps'] = []
        
        self.current_data['reps'].append(rep_data)
        self.logger.debug(f"Added rep #{rep_data.get('rep_number', 'unknown')}")
    
    def update_summary(self, summary: Dict[str, Any]) -> None:
        """
        Update summary statistics (real-time update).
        
        Args:
            summary: Updated summary data
        """
        self.current_data['summary'] = summary
        self.logger.debug("Summary updated")
    
    def save_to_file(
        self,
        filepath: str,
        data: Optional[Dict[str, Any]] = None,
        pretty: bool = True
    ) -> bool:
        """
        Save report to JSON file.
        
        Args:
            filepath: Path to save file
            data: Data to save (uses current_data if None)
            pretty: Whether to pretty-print JSON
            
        Returns:
            True if successful, False otherwise
        """
        try:
            data_to_save = data if data is not None else self.current_data
            
            with open(filepath, 'w') as f:
                if pretty:
                    json.dump(data_to_save, f, indent=2)
                else:
                    json.dump(data_to_save, f)
            
            self.logger.info(f"Report saved to: {filepath}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save report: {e}")
            return False
    
    def to_json_string(
        self,
        data: Optional[Dict[str, Any]] = None,
        pretty: bool = True
    ) -> str:
        """
        Convert report to JSON string.
        
        Args:
            data: Data to convert (uses current_data if None)
            pretty: Whether to pretty-print JSON
            
        Returns:
            JSON string
        """
        data_to_convert = data if data is not None else self.current_data
        
        if pretty:
            return json.dumps(data_to_convert, indent=2)
        else:
            return json.dumps(data_to_convert)
    
    def load_from_file(self, filepath: str) -> Optional[Dict[str, Any]]:
        """
        Load report from JSON file.
        
        Args:
            filepath: Path to JSON file
            
        Returns:
            Loaded data or None if failed
        """
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            self.logger.info(f"Report loaded from: {filepath}")
            return data
            
        except Exception as e:
            self.logger.error(f"Failed to load report: {e}")
            return None
    
    def get_current_report(self) -> Dict[str, Any]:
        """
        Get the current report data.
        
        Returns:
            Current report dictionary
        """
        return self.current_data.copy()
    
    def reset(self) -> None:
        """Reset the current report data."""
        self.current_data = {}
        self.logger.debug("Report data reset")

