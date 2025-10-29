"""Main entry point for Cleye - Interactive CLI tool for extracting Python code from chat logs."""

import sys
from typing import Optional

from .cli import CLIManager
from .parsers import CodeExtractor
from .managers.save_session_config import SessionConfigManager
from .utils.logger import setup_logging, get_logger

# Set up logging
logger = setup_logging("cleye.log")


class CleyeApp:
    """Main application class for Cleye."""
    
    def __init__(self):
        """Initialize the application."""
        self.cli = CLIManager()
        self.extractor = CodeExtractor()
        self.config_manager = SessionConfigManager()
        self.logger = get_logger(__name__)
        
        # Load saved configuration
        self.config = self.config_manager.load_config()
        self.cli.import_path = self.config.get("import_path")
        self.cli.export_path = self.config.get("export_path")
        
        # Set file extensions from config
        if self.config.get("file_extensions"):
            self.extractor.set_file_extensions(self.config["file_extensions"])
    
    def run(self):
        """Run the main application loop."""
        try:
            self.cli.display_welcome()
            
            while True:
                choice = self.cli.display_main_menu()
                
                if choice == "1":
                    self._handle_extraction()
                elif choice == "2":
                    self._handle_path_configuration()
                elif choice == "3":
                    self._handle_show_paths()
                elif choice == "4":
                    if self.cli.confirm_exit():
                        break
                        
        except KeyboardInterrupt:
            self.cli.display_info("Exiting...")
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            self.cli.display_error(f"An unexpected error occurred: {e}")
        finally:
            self.logger.info("Application closed")
    
    def _handle_extraction(self):
        """Handle code extraction process."""
        if not self.cli.import_path or not self.cli.export_path:
            self.cli.display_error("Please set import and export paths first.")
            return
            
        self.cli.display_info("Starting code extraction...")
        
        try:
            results = self.extractor.extract_from_directory(
                self.cli.import_path, 
                self.cli.export_path
            )
            
            self.cli.display_extraction_results(results)
            
            # Count total code blocks
            total_blocks = sum(len(r["code_blocks"]) for r in results)
            if total_blocks > 0:
                self.cli.display_success(f"Extracted {total_blocks} code blocks from {len(results)} files")
            else:
                self.cli.display_info("No Python code found in the specified files")
                
        except Exception as e:
            self.logger.error(f"Extraction failed: {e}")
            self.cli.display_error(f"Extraction failed: {e}")
    
    def _handle_path_configuration(self):
        """Handle path configuration."""
        try:
            import_path, export_path = self.cli.prompt_paths()
            
            # Update configuration
            if self.config_manager.update_paths(import_path, export_path):
                self.cli.display_success("Paths configured successfully")
            else:
                self.cli.display_error("Failed to save configuration")
                
        except Exception as e:
            self.logger.error(f"Path configuration failed: {e}")
            self.cli.display_error(f"Configuration failed: {e}")
    
    def _handle_show_paths(self):
        """Handle showing current paths."""
        self.cli.show_current_paths()


def main():
    """Main entry point."""
    try:
        app = CleyeApp()
        app.run()
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()