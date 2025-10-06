"""
Tests for the drawings_db module.
"""

import pytest
from backend.drawings_db import (
    drawings_in_memory,
    get_drawing,
    update_drawing,
    get_all_drawings,
    drawing_exists
)


@pytest.fixture
def clean_db():
    """Clear the in-memory database before each test."""
    drawings_in_memory.clear()
    yield
    drawings_in_memory.clear()


class TestGetDrawing:
    """Tests for get_drawing function."""
    
    def test_get_new_drawing(self, clean_db):
        """Test getting a drawing that doesn't exist creates a new one with default layers."""
        drawing = get_drawing("test-drawing")
        
        assert drawing is not None
        assert drawing["id"] == "test-drawing"
        # New drawings come with 2 default layers: square and blob
        assert len(drawing["layers"]) == 2
        assert drawing["layers"][0]["id"] == "default-square"
        assert drawing["layers"][1]["id"] == "default-blob"
        assert "created_at" in drawing
        assert "updated_at" in drawing
    
    def test_get_existing_drawing(self, clean_db):
        """Test getting an existing drawing returns the same object."""
        # Create initial drawing (comes with 2 default layers)
        drawing1 = get_drawing("test-drawing")
        drawing1["layers"].append({"id": "layer1", "data": "test"})
        
        # Get the same drawing again
        drawing2 = get_drawing("test-drawing")
        
        assert drawing1 is drawing2
        # Should have 3 layers: 2 default + 1 added
        assert len(drawing2["layers"]) == 3
        assert drawing2["layers"][2]["id"] == "layer1"
    
    def test_get_multiple_drawings(self, clean_db):
        """Test getting multiple different drawings."""
        drawing1 = get_drawing("drawing-1")
        drawing2 = get_drawing("drawing-2")
        
        assert drawing1["id"] == "drawing-1"
        assert drawing2["id"] == "drawing-2"
        assert drawing1 is not drawing2


class TestUpdateDrawing:
    """Tests for update_drawing function."""
    
    def test_update_drawing(self, clean_db):
        """Test updating a drawing."""
        # Create initial drawing
        get_drawing("test-drawing")
        
        # Update it
        new_data = {
            "id": "test-drawing",
            "layers": [{"id": "layer1"}],
            "created_at": "2025-01-01",
            "updated_at": "2025-01-02"
        }
        update_drawing("test-drawing", new_data)
        
        # Verify update
        drawing = get_drawing("test-drawing")
        assert len(drawing["layers"]) == 1
        assert drawing["updated_at"] == "2025-01-02"
    
    def test_update_nonexistent_drawing(self, clean_db):
        """Test updating a drawing that doesn't exist yet."""
        new_data = {
            "id": "new-drawing",
            "layers": [{"id": "layer1"}],
            "created_at": None,
            "updated_at": None
        }
        update_drawing("new-drawing", new_data)
        
        # Verify it was added
        assert drawing_exists("new-drawing")
        drawing = get_drawing("new-drawing")
        assert len(drawing["layers"]) == 1


class TestDrawingExists:
    """Tests for drawing_exists function."""
    
    def test_drawing_exists_true(self, clean_db):
        """Test that drawing_exists returns True for existing drawing."""
        get_drawing("test-drawing")
        assert drawing_exists("test-drawing") is True
    
    def test_drawing_exists_false(self, clean_db):
        """Test that drawing_exists returns False for non-existing drawing."""
        assert drawing_exists("nonexistent") is False
    
    def test_drawing_exists_after_update(self, clean_db):
        """Test that drawing_exists returns True after update."""
        update_drawing("test-drawing", {"id": "test-drawing", "layers": []})
        assert drawing_exists("test-drawing") is True


class TestGetAllDrawings:
    """Tests for get_all_drawings function."""
    
    def test_get_all_drawings_empty(self, clean_db):
        """Test getting all drawings when database is empty."""
        drawings = get_all_drawings()
        assert drawings == {}
    
    def test_get_all_drawings_multiple(self, clean_db):
        """Test getting all drawings with multiple entries."""
        get_drawing("drawing-1")
        get_drawing("drawing-2")
        get_drawing("drawing-3")
        
        drawings = get_all_drawings()
        assert len(drawings) == 3
        assert "drawing-1" in drawings
        assert "drawing-2" in drawings
        assert "drawing-3" in drawings
    
    def test_get_all_drawings_returns_reference(self, clean_db):
        """Test that get_all_drawings returns a reference to the actual dictionary."""
        get_drawing("test-drawing")
        
        drawings1 = get_all_drawings()
        drawings2 = get_all_drawings()
        
        assert drawings1 is drawings2


class TestDrawingDataIntegrity:
    """Tests for data integrity and edge cases."""
    
    def test_layer_data_persistence(self, clean_db):
        """Test that layer data persists correctly."""
        drawing = get_drawing("persist-test")
        
        # Replace default layers with test layers
        drawing["layers"] = [
            {
                "id": "layer1",
                "isVisible": True,
                "polygon": [{"x": 0, "y": 0}]
            },
            {
                "id": "layer2",
                "isVisible": False,
                "polygon": [{"x": 10, "y": 10}]
            }
        ]
        
        update_drawing("persist-test", drawing)
        retrieved = get_drawing("persist-test")
        
        assert len(retrieved["layers"]) == 2
    
    def test_special_characters_in_id(self, clean_db):
        """Test that special characters in IDs are handled correctly."""
        special_ids = [
            "drawing-with-dashes",
            "drawing_with_underscores",
            "drawing123",
            "UPPERCASE",
            "MixedCase123"
        ]
        
        for drawing_id in special_ids:
            drawing = get_drawing(drawing_id)
            assert drawing["id"] == drawing_id
            assert drawing_exists(drawing_id)
    
    def test_empty_layers_list(self, clean_db):
        """Test handling of drawings with cleared layers."""
        drawing = get_drawing("empty-drawing")
        # Clear the default layers
        drawing["layers"] = []
        update_drawing("empty-drawing", drawing)
        
        retrieved = get_drawing("empty-drawing")
        assert retrieved["layers"] == []
        assert isinstance(drawing["layers"], list)
