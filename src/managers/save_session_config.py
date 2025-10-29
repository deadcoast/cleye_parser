"""Configuration management for Cleye."""

import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

from ..utils.logger import get_logger

logger = get_logger(__name__)


class ConfigFileNotFoundError(IOError):
    """Raised when a session configuration file is not found."""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        super().__init__(f"Config file not found: {file_path}")


class SessionConfigManager:
    """Manages session configuration for Cleye."""
    
    def __init__(self, config_path: str = "cleye_config.json"):
        """Initialize configuration manager.
        
        Args:
            config_path: Path to configuration file
        """
        self.config_path = Path(config_path)
        self.logger = get_logger(__name__)
        
    def save_config(self, config_data: Dict[str, Any]) -> bool:
        """Save configuration to file.
        
        Args:
            config_data: Configuration data to save
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create backup if file exists
            if self.config_path.exists():
                backup_path = self.config_path.with_suffix(f".backup_{datetime.now().strftime('%Y%m%d%H%M%S')}.json")
                self.config_path.rename(backup_path)
                self.logger.info(f"Created backup: {backup_path}")
            
            # Save new config
            with open(self.config_path, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            self.logger.success(f"Configuration saved to {self.config_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save configuration: {e}")
            return False
            
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file.
        
        Returns:
            Configuration data or default values
        """
        if not self.config_path.exists():
            self.logger.warning(f"Config file not found: {self.config_path}")
            return self._get_default_config()
            
        try:
            with open(self.config_path, 'r') as f:
                config = json.load(f)
            self.logger.success(f"Configuration loaded from {self.config_path}")
            return config
            
        except Exception as e:
            self.logger.error(f"Failed to load configuration: {e}")
            return self._get_default_config()
            
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration values.
        
        Returns:
            Default configuration dictionary
        """
        return {
            "import_path": "",
            "export_path": "",
            "file_extensions": [".log"],
            "last_used": datetime.now().isoformat()
        }
        
    def update_paths(self, import_path: str, export_path: str) -> bool:
        """Update import and export paths.
        
        Args:
            import_path: Import directory path
            export_path: Export directory path
            
        Returns:
            True if successful, False otherwise
        """
        config = self.load_config()
        config["import_path"] = import_path
        config["export_path"] = export_path
        config["last_used"] = datetime.now().isoformat()
        
        return self.save_config(config)
        
    def update_file_extensions(self, extensions: list) -> bool:
        """Update file extensions filter.
        
        Args:
            extensions: List of file extensions
            
        Returns:
            True if successful, False otherwise
        """
        config = self.load_config()
        config["file_extensions"] = extensions
        config["last_used"] = datetime.now().isoformat()
        
        return self.save_config(config)
