"""
Persistence module for saving and loading drawings to/from disk.
"""

import json
import os
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime

# Directory where drawing files will be stored
DATA_DIR = Path("drawing_data")


def ensure_data_directory():
    """Create the data directory if it doesn't exist."""
    DATA_DIR.mkdir(exist_ok=True)


def get_drawing_filepath(drawing_id: str) -> Path:
    """
    Get the file path for a drawing.
    
    Args:
        drawing_id: The unique identifier for the drawing
        
    Returns:
        Path object for the drawing file
    """
    # Sanitize the drawing_id to prevent directory traversal
    safe_id = "".join(c for c in drawing_id if c.isalnum() or c in ('-', '_'))
    return DATA_DIR / f"{safe_id}.json"


def save_drawing_to_disk(drawing_id: str, drawing_data: dict):
    """
    Save a single drawing to disk.
    
    Args:
        drawing_id: The unique identifier for the drawing
        drawing_data: The drawing data to save
    """
    ensure_data_directory()
    filepath = get_drawing_filepath(drawing_id)
    
    # Add timestamp
    drawing_data["updated_at"] = datetime.now().isoformat()
    
    try:
        with open(filepath, 'w') as f:
            json.dump(drawing_data, f, indent=2)
        print(f"Saved drawing '{drawing_id}' to disk")
    except Exception as e:
        print(f"Error saving drawing '{drawing_id}': {e}")


def save_all_drawings_to_disk(drawings: Dict[str, dict]):
    """
    Save all drawings to disk.
    
    Args:
        drawings: Dictionary of all drawings to save
    """
    ensure_data_directory()
    for drawing_id, drawing_data in drawings.items():
        save_drawing_to_disk(drawing_id, drawing_data)


def load_drawing_from_disk(drawing_id: str) -> Optional[dict]:
    """
    Load a drawing from disk.
    
    Args:
        drawing_id: The unique identifier for the drawing
        
    Returns:
        The drawing data if found, None otherwise
    """
    filepath = get_drawing_filepath(drawing_id)
    
    if not filepath.exists():
        return None
    
    try:
        with open(filepath, 'r') as f:
            drawing_data = json.load(f)
        print(f"Loaded drawing '{drawing_id}' from disk")
        return drawing_data
    except Exception as e:
        print(f"Error loading drawing '{drawing_id}': {e}")
        return None


def load_all_drawings_from_disk() -> Dict[str, dict]:
    """
    Load all drawings from disk.
    
    Returns:
        Dictionary with all loaded drawings
    """
    ensure_data_directory()
    drawings = {}
    
    for filepath in DATA_DIR.glob("*.json"):
        try:
            with open(filepath, 'r') as f:
                drawing_data = json.load(f)
                drawing_id = drawing_data.get("id")
                if drawing_id:
                    drawings[drawing_id] = drawing_data
                    print(f"Loaded drawing '{drawing_id}' from disk")
        except Exception as e:
            print(f"Error loading drawing from {filepath}: {e}")
    
    return drawings
