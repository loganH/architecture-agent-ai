"""
Utility functions for the Architecture Agent AI application.
"""

import json
import logging
import os
from pathlib import Path
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


def validate_json_output(file_path: Path, required_keys: List[str] = None) -> bool:
    """
    Validate that a JSON file exists and contains required keys.
    
    Args:
        file_path: Path to the JSON file
        required_keys: List of required keys in the JSON structure
        
    Returns:
        bool: True if validation passes, False otherwise
    """
    try:
        if not file_path.exists():
            logger.error(f"JSON file not found: {file_path}")
            return False
            
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        if required_keys:
            missing_keys = [key for key in required_keys if key not in data]
            if missing_keys:
                logger.error(f"Missing required keys in {file_path}: {missing_keys}")
                return False
                
        logger.info(f"JSON validation passed for {file_path}")
        return True
        
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in {file_path}: {e}")
        return False
    except Exception as e:
        logger.error(f"Error validating JSON file {file_path}: {e}")
        return False


def format_json_output(file_path: Path, indent: int = 2) -> bool:
    """
    Format a JSON file with proper indentation.
    
    Args:
        file_path: Path to the JSON file
        indent: Number of spaces for indentation
        
    Returns:
        bool: True if formatting successful, False otherwise
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False)
            
        logger.info(f"JSON file formatted successfully: {file_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error formatting JSON file {file_path}: {e}")
        return False


def load_yaml_config(file_path: Path) -> Dict[str, Any]:
    """
    Load and parse a YAML configuration file.
    
    Args:
        file_path: Path to the YAML file
        
    Returns:
        Dict containing the parsed YAML data
        
    Raises:
        FileNotFoundError: If the file doesn't exist
        Exception: If the YAML is invalid
    """
    try:
        # Import yaml here to avoid global import issues
        import yaml
        
        if not file_path.exists():
            raise FileNotFoundError(f"YAML file not found: {file_path}")
            
        with open(file_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
            
        logger.info(f"YAML configuration loaded successfully: {file_path}")
        return data or {}
        
    except ImportError:
        logger.error("PyYAML package not installed. Install with: pip install PyYAML")
        raise
    except Exception as e:
        logger.error(f"Error loading YAML file {file_path}: {e}")
        raise


def ensure_directory_exists(dir_path: Path) -> bool:
    """
    Ensure a directory exists, creating it if necessary.
    
    Args:
        dir_path: Path to the directory
        
    Returns:
        bool: True if directory exists or was created successfully
    """
    try:
        dir_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Directory ensured: {dir_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error creating directory {dir_path}: {e}")
        return False


def cleanup_output_files(output_dir: Path, keep_latest: int = 5) -> bool:
    """
    Clean up old output files, keeping only the most recent ones.
    
    Args:
        output_dir: Path to the output directory
        keep_latest: Number of latest files to keep for each type
        
    Returns:
        bool: True if cleanup successful
    """
    try:
        if not output_dir.exists():
            return True
            
        # Group files by type (extension)
        file_groups = {}
        for file_path in output_dir.iterdir():
            if file_path.is_file():
                ext = file_path.suffix
                if ext not in file_groups:
                    file_groups[ext] = []
                file_groups[ext].append(file_path)
        
        # Sort each group by modification time and remove old files
        for ext, files in file_groups.items():
            files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            files_to_remove = files[keep_latest:]
            
            for file_path in files_to_remove:
                try:
                    file_path.unlink()
                    logger.info(f"Removed old file: {file_path}")
                except Exception as e:
                    logger.warning(f"Could not remove file {file_path}: {e}")
        
        logger.info(f"Cleanup completed for {output_dir}")
        return True
        
    except Exception as e:
        logger.error(f"Error during cleanup of {output_dir}: {e}")
        return False


def get_file_summary(file_path: Path) -> Dict[str, Any]:
    """
    Get summary information about a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Dict containing file summary information
    """
    try:
        if not file_path.exists():
            return {"exists": False}
            
        stat = file_path.stat()
        
        summary = {
            "exists": True,
            "size_bytes": stat.st_size,
            "modified_time": stat.st_mtime,
            "is_readable": file_path.is_file() and os.access(file_path, os.R_OK),
            "extension": file_path.suffix
        }
        
        # Add content-specific information
        if file_path.suffix == '.json':
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                summary["json_keys"] = list(data.keys()) if isinstance(data, dict) else []
                summary["valid_json"] = True
            except:
                summary["valid_json"] = False
        
        elif file_path.suffix in ['.md', '.txt']:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                summary["line_count"] = len(content.splitlines())
                summary["char_count"] = len(content)
            except:
                summary["readable"] = False
        
        return summary
        
    except Exception as e:
        logger.error(f"Error getting file summary for {file_path}: {e}")
        return {"exists": False, "error": str(e)}


def validate_environment() -> Dict[str, bool]:
    """
    Validate the environment setup for running the architecture agent.
    
    Returns:
        Dict with validation results for different components
    """
    validation_results = {
        "python_version": False,
        "required_packages": False,
        "input_files": False,
        "prompt_files": False,
        "output_directory": False,
        "api_key": False
    }
    
    try:
        import sys
        # Check Python version (3.8+)
        if sys.version_info >= (3, 8):
            validation_results["python_version"] = True
        
        # Check required packages
        try:
            import crewai
            import crewai_tools
            import dotenv
            validation_results["required_packages"] = True
        except ImportError:
            pass
        
        # Check input files
        base_path = Path(__file__).parent.parent
        input_files = [
            base_path / "input" / "business_requirements.md",
            base_path / "input" / "org_preferences.yaml"
        ]
        
        if all(f.exists() for f in input_files):
            validation_results["input_files"] = True
        
        # Check prompt files
        prompt_files = [
            base_path / "prompts" / "enterprise_requirement_analyst.txt",
            base_path / "prompts" / "org_preference_interpreter.txt"
        ]
        
        if all(f.exists() for f in prompt_files):
            validation_results["prompt_files"] = True
        
        # Check output directory
        output_dir = base_path / "output"
        if output_dir.exists() and output_dir.is_dir():
            validation_results["output_directory"] = True
        
        # Check API key
        import os
        if os.getenv("OPENAI_API_KEY"):
            validation_results["api_key"] = True
        
    except Exception as e:
        logger.error(f"Error during environment validation: {e}")
    
    return validation_results
