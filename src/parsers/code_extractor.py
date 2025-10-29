"""Consolidated code extraction and parsing logic."""

import os
import re
from typing import List, Dict, Optional, Tuple
from pathlib import Path

from ..utils.logger import get_logger

logger = get_logger(__name__)


class CodeExtractor:
    """Consolidated code extraction functionality."""
    
    # Regex patterns for different extraction strategies
    PATTERNS = {
        "basic": r'```python\s*(.*?)\s*```',
        "multiline": r'```python\n(.*?)\n```',
        "precise": r'(?<!\\)`{3}python\n(.*?)\n`{3}',
        "final": r'(?<!`)```python\s+(.*?)\s+```(?!`)'
    }
    
    def __init__(self, file_extensions: Optional[List[str]] = None):
        """Initialize code extractor.
        
        Args:
            file_extensions: List of file extensions to process (default: ['.log'])
        """
        self.file_extensions = file_extensions or ['.log']
        self.compiled_patterns = {
            name: re.compile(pattern, re.DOTALL) 
            for name, pattern in self.PATTERNS.items()
        }
        
    def search_files(self, directory: str) -> List[str]:
        """Search for files with specified extensions in directory.
        
        Args:
            directory: Directory to search
            
        Returns:
            List of file paths found
        """
        files_found = []
        try:
            for root, _, files in os.walk(directory):
                for file in files:
                    if any(file.endswith(ext) for ext in self.file_extensions):
                        files_found.append(os.path.join(root, file))
            logger.info(f"Found {len(files_found)} files in {directory}")
        except Exception as e:
            logger.error(f"Error searching directory {directory}: {e}")
            
        return files_found
        
    def extract_from_file(self, file_path: str) -> List[str]:
        """Extract Python code blocks from a single file.
        
        Args:
            file_path: Path to file to process
            
        Returns:
            List of extracted code blocks
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return self.extract_from_content(content)
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return []
            
    def extract_from_content(self, content: str) -> List[str]:
        """Extract Python code blocks from content string.
        
        Args:
            content: String content to process
            
        Returns:
            List of extracted code blocks
        """
        code_blocks = []
        
        # Try each pattern and collect unique results
        for pattern_name, pattern in self.compiled_patterns.items():
            try:
                matches = pattern.findall(content)
                for match in matches:
                    cleaned = match.strip()
                    if cleaned and cleaned not in code_blocks:
                        code_blocks.append(cleaned)
            except Exception as e:
                logger.warning(f"Error with pattern {pattern_name}: {e}")
                
        logger.info(f"Extracted {len(code_blocks)} code blocks")
        return code_blocks
        
    def extract_from_directory(self, import_path: str, export_path: str) -> List[Dict[str, any]]:
        """Extract code from all files in directory and save results.
        
        Args:
            import_path: Directory to search for files
            export_path: Directory to save extracted code
            
        Returns:
            List of extraction results
        """
        results = []
        files = self.search_files(import_path)
        
        if not files:
            logger.warning(f"No files found in {import_path}")
            return results
            
        for file_path in files:
            code_blocks = self.extract_from_file(file_path)
            
            result = {
                "file": file_path,
                "code_blocks": code_blocks,
                "saved_files": []
            }
            
            if code_blocks:
                # Save extracted code to files
                base_name = Path(file_path).stem
                for i, code in enumerate(code_blocks, 1):
                    output_file = os.path.join(export_path, f"{base_name}_code_{i}.py")
                    try:
                        with open(output_file, 'w', encoding='utf-8') as f:
                            f.write(code)
                        result["saved_files"].append(output_file)
                        logger.info(f"Saved code block to {output_file}")
                    except Exception as e:
                        logger.error(f"Error saving {output_file}: {e}")
                        
            results.append(result)
            
        return results
        
    def validate_extension(self, extension: str) -> bool:
        """Validate file extension format.
        
        Args:
            extension: Extension to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not isinstance(extension, str):
            return False
            
        extension = extension.strip().lower()
        if extension.startswith('.'):
            extension = extension[1:]
            
        # Check for valid characters (alphanumeric and underscore)
        return bool(extension and all(c.isalnum() or c == '_' for c in extension))
        
    def set_file_extensions(self, extensions: List[str]) -> List[str]:
        """Set and validate file extensions.
        
        Args:
            extensions: List of extensions to set
            
        Returns:
            List of valid extensions
        """
        valid_extensions = []
        for ext in extensions:
            if self.validate_extension(ext):
                if not ext.startswith('.'):
                    ext = f'.{ext}'
                valid_extensions.append(ext)
            else:
                logger.warning(f"Invalid extension: {ext}")
                
        self.file_extensions = valid_extensions
        logger.info(f"Set file extensions: {self.file_extensions}")
        return valid_extensions
