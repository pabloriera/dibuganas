"""
Tests for the persistence module.
"""

import pytest
import json
import tempfile
import shutil
from pathlib import Path
from datetime import datetime

from backend import persistence
from backend.persistence import (
    ensure_data_directory,
    get_drawing_filepath,
    save_drawing_to_disk,
    save_all_drawings_to_disk,
    load_drawing_from_disk,
    load_all_drawings_from_disk
)


@pytest.fixture
def temp_data_dir(monkeypatch):
    """Create a temporary directory for test data."""
    temp_dir = tempfile.mkdtemp()
    temp_path = Path(temp_dir)
    
    # Monkey patch the DATA_DIR in persistence module
    monkeypatch.setattr(persistence, 'DATA_DIR', temp_path)
    
    yield temp_path
    
    # Cleanup
    shutil.rmtree(temp_dir)


class TestDataDirectory:
    """Tests for data directory management."""
    
    def test_ensure_data_directory_creates_dir(self, temp_data_dir):
        """Test that ensure_data_directory creates the directory if it doesn't exist."""
        # Remove the directory
        if temp_data_dir.exists():
            shutil.rmtree(temp_data_dir)
        
        assert not temp_data_dir.exists()
        ensure_data_directory()
        assert temp_data_dir.exists()
    
    def test_ensure_data_directory_idempotent(self, temp_data_dir):
        """Test that ensure_data_directory can be called multiple times safely."""
        ensure_data_directory()
        ensure_data_directory()
        assert temp_data_dir.exists()


class TestGetDrawingFilepath:
    """Tests for get_drawing_filepath function."""
    
    def test_normal_drawing_id(self, temp_data_dir):
        """Test filepath generation for normal drawing ID."""
        filepath = get_drawing_filepath("my-drawing")
        assert filepath.name == "my-drawing.json"
        assert filepath.parent == temp_data_dir
    
    def test_sanitize_special_characters(self, temp_data_dir):
        """Test that special characters are sanitized."""
        filepath = get_drawing_filepath("my/../../dangerous")
        # Should only contain alphanumeric, dashes, and underscores
        assert filepath.name == "mydangerous.json"
    
    def test_sanitize_spaces(self, temp_data_dir):
        """Test that spaces are removed."""
        filepath = get_drawing_filepath("my drawing name")
        assert " " not in filepath.name
        assert filepath.name == "mydrawingname.json"
    
    def test_preserve_valid_characters(self, temp_data_dir):
        """Test that valid characters are preserved."""
        filepath = get_drawing_filepath("valid-drawing_123")
        assert filepath.name == "valid-drawing_123.json"


class TestSaveDrawing:
    """Tests for save_drawing_to_disk function."""
    
    def test_save_simple_drawing(self, temp_data_dir):
        """Test saving a simple drawing to disk."""
        drawing_data = {
            "id": "test-drawing",
            "layers": [],
            "created_at": None,
            "updated_at": None
        }
        
        save_drawing_to_disk("test-drawing", drawing_data)
        
        filepath = get_drawing_filepath("test-drawing")
        assert filepath.exists()
        
        with open(filepath, 'r') as f:
            loaded = json.load(f)
        
        assert loaded["id"] == "test-drawing"
        assert "updated_at" in loaded
        assert loaded["updated_at"] is not None
    
    def test_save_drawing_with_layers(self, temp_data_dir):
        """Test saving a drawing with layer data."""
        drawing_data = {
            "id": "complex-drawing",
            "layers": [
                {
                    "id": "layer1",
                    "polygon": [{"x": 0, "y": 0}, {"x": 10, "y": 10}],
                    "isVisible": True,
                    "drawingData": [
                        {"type": "line", "from": {"x": 0, "y": 0}, "to": {"x": 5, "y": 5}}
                    ]
                }
            ],
            "created_at": "2025-01-01T00:00:00",
            "updated_at": None
        }
        
        save_drawing_to_disk("complex-drawing", drawing_data)
        
        filepath = get_drawing_filepath("complex-drawing")
        with open(filepath, 'r') as f:
            loaded = json.load(f)
        
        assert len(loaded["layers"]) == 1
        assert loaded["layers"][0]["id"] == "layer1"
        assert len(loaded["layers"][0]["polygon"]) == 2
        assert len(loaded["layers"][0]["drawingData"]) == 1
    
    def test_save_updates_timestamp(self, temp_data_dir):
        """Test that saving updates the updated_at timestamp."""
        drawing_data = {
            "id": "test-drawing",
            "layers": [],
            "created_at": None,
            "updated_at": None
        }
        
        save_drawing_to_disk("test-drawing", drawing_data)
        
        # Verify timestamp was added
        assert drawing_data["updated_at"] is not None
        # Verify it's a valid ISO format timestamp
        datetime.fromisoformat(drawing_data["updated_at"])


class TestLoadDrawing:
    """Tests for load_drawing_from_disk function."""
    
    def test_load_existing_drawing(self, temp_data_dir):
        """Test loading a drawing that exists on disk."""
        # First save a drawing
        drawing_data = {
            "id": "test-drawing",
            "layers": [{"id": "layer1"}],
            "created_at": None,
            "updated_at": "2025-01-01T00:00:00"
        }
        save_drawing_to_disk("test-drawing", drawing_data)
        
        # Now load it
        loaded = load_drawing_from_disk("test-drawing")
        
        assert loaded is not None
        assert loaded["id"] == "test-drawing"
        assert len(loaded["layers"]) == 1
    
    def test_load_nonexistent_drawing(self, temp_data_dir):
        """Test loading a drawing that doesn't exist returns None."""
        loaded = load_drawing_from_disk("nonexistent")
        assert loaded is None
    
    def test_load_preserves_data_types(self, temp_data_dir):
        """Test that loading preserves data types correctly."""
        drawing_data = {
            "id": "test-drawing",
            "layers": [
                {
                    "id": "layer1",
                    "polygon": [{"x": 10.5, "y": 20.3}],
                    "isVisible": True
                }
            ],
            "created_at": None,
            "updated_at": "2025-01-01T00:00:00"
        }
        save_drawing_to_disk("test-drawing", drawing_data)
        
        loaded = load_drawing_from_disk("test-drawing")
        
        assert isinstance(loaded["layers"][0]["polygon"][0]["x"], float)
        assert isinstance(loaded["layers"][0]["isVisible"], bool)


class TestSaveAllDrawings:
    """Tests for save_all_drawings_to_disk function."""
    
    def test_save_multiple_drawings(self, temp_data_dir):
        """Test saving multiple drawings at once."""
        drawings = {
            "drawing1": {"id": "drawing1", "layers": []},
            "drawing2": {"id": "drawing2", "layers": []},
            "drawing3": {"id": "drawing3", "layers": []}
        }
        
        save_all_drawings_to_disk(drawings)
        
        # Verify all files were created
        assert get_drawing_filepath("drawing1").exists()
        assert get_drawing_filepath("drawing2").exists()
        assert get_drawing_filepath("drawing3").exists()
    
    def test_save_empty_dict(self, temp_data_dir):
        """Test saving an empty dictionary doesn't cause errors."""
        save_all_drawings_to_disk({})
        # Should complete without error


class TestLoadAllDrawings:
    """Tests for load_all_drawings_from_disk function."""
    
    def test_load_all_drawings(self, temp_data_dir):
        """Test loading all drawings from disk."""
        # Save multiple drawings
        drawings = {
            "drawing1": {"id": "drawing1", "layers": []},
            "drawing2": {"id": "drawing2", "layers": []},
            "drawing3": {"id": "drawing3", "layers": []}
        }
        save_all_drawings_to_disk(drawings)
        
        # Load all
        loaded = load_all_drawings_from_disk()
        
        assert len(loaded) == 3
        assert "drawing1" in loaded
        assert "drawing2" in loaded
        assert "drawing3" in loaded
    
    def test_load_all_from_empty_directory(self, temp_data_dir):
        """Test loading from empty directory returns empty dict."""
        loaded = load_all_drawings_from_disk()
        assert loaded == {}
    
    def test_load_all_skips_invalid_files(self, temp_data_dir, capfd):
        """Test that invalid JSON files are skipped."""
        ensure_data_directory()
        
        # Create a valid drawing
        valid_drawing = {"id": "valid", "layers": []}
        save_drawing_to_disk("valid", valid_drawing)
        
        # Create an invalid JSON file
        invalid_file = temp_data_dir / "invalid.json"
        with open(invalid_file, 'w') as f:
            f.write("{ invalid json }")
        
        # Load all - should load the valid one and skip the invalid
        loaded = load_all_drawings_from_disk()
        
        assert "valid" in loaded
        assert len(loaded) == 1


class TestPersistenceIntegration:
    """Integration tests for the persistence system."""
    
    def test_save_and_load_roundtrip(self, temp_data_dir):
        """Test that data survives a save-load roundtrip."""
        original = {
            "id": "test-drawing",
            "layers": [
                {
                    "id": "layer1",
                    "polygon": [
                        {"x": 0, "y": 0},
                        {"x": 100, "y": 0},
                        {"x": 100, "y": 100},
                        {"x": 0, "y": 100}
                    ],
                    "isVisible": True,
                    "drawingData": [
                        {
                            "type": "line",
                            "from": {"x": 10, "y": 10},
                            "to": {"x": 90, "y": 90},
                            "color": "#FF0000",
                            "size": 5
                        }
                    ]
                }
            ],
            "created_at": "2025-01-01T00:00:00",
            "updated_at": None
        }
        
        save_drawing_to_disk("test-drawing", original)
        loaded = load_drawing_from_disk("test-drawing")
        
        assert loaded["id"] == original["id"]
        assert len(loaded["layers"]) == len(original["layers"])
        assert loaded["layers"][0]["polygon"] == original["layers"][0]["polygon"]
        assert loaded["layers"][0]["drawingData"] == original["layers"][0]["drawingData"]
