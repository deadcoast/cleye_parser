"""Menu definitions for Cleye CLI."""

from typing import Dict, List, Any


class MenuDefinitions:
    """Centralized menu definitions."""
    
    def __init__(self):
        self.main_menu_options = {
            "1": "Extract Python code from chat logs",
            "2": "Set import/export paths", 
            "3": "Show current paths",
            "4": "Exit"
        }
        
        self.extraction_menu_options = {
            "1": "Start extraction",
            "2": "Configure filters",
            "3": "Back to main menu"
        }
        
    def get_main_menu(self) -> Dict[str, str]:
        """Get main menu options."""
        return self.main_menu_options.copy()
        
    def get_extraction_menu(self) -> Dict[str, str]:
        """Get extraction menu options."""
        return self.extraction_menu_options.copy()
        
    def get_file_extensions_prompt(self) -> str:
        """Get file extensions prompt text."""
        return "Enter file extensions to filter (comma-separated, e.g., 'txt,csv,log'):"
        
    def get_path_prompts(self) -> Dict[str, str]:
        """Get path prompt texts."""
        return {
            "import": "Enter directory to search for chat logs",
            "export": "Enter directory to save extracted code"
        }
