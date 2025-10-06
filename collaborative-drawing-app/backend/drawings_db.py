"""
In-memory database for storing drawing data.
"""

# Global dictionary to store all drawings in memory
# Key: drawing_id (str)
# Value: dict with drawing data (layers, metadata, etc.)
drawings_in_memory = {}


def get_drawing(drawing_id: str) -> dict:
    """
    Get a drawing from memory. If it doesn't exist, create a new drawing with a default square and blob.
    
    Args:
        drawing_id: The unique identifier for the drawing
        
    Returns:
        The drawing data dictionary
    """
    if drawing_id not in drawings_in_memory:
        # Create a square polygon (centered at 400, 300 with size 200x200)
        square_polygon = [
            [300, 200],  # Top-left
            [500, 200],  # Top-right
            [500, 400],  # Bottom-right
            [300, 400]   # Bottom-left
        ]
        
        # Create a blob drawing inside the square (organic curved shape)
        blob_drawing = [
            [350, 250], [360, 245], [370, 243], [380, 242],
            [390, 243], [400, 245], [410, 248], [420, 252],
            [428, 258], [435, 265], [440, 273], [444, 282],
            [446, 292], [447, 302], [446, 312], [444, 321],
            [440, 330], [434, 338], [427, 345], [418, 350],
            [408, 354], [398, 356], [388, 356], [378, 354],
            [368, 350], [359, 344], [352, 336], [347, 327],
            [344, 317], [342, 307], [342, 297], [343, 287],
            [345, 277], [348, 268], [351, 260], [354, 254]
        ]
        
        # Convert polygon arrays to {x, y} objects for frontend
        square_polygon_objects = [{"x": p[0], "y": p[1]} for p in square_polygon]
        blob_drawing_objects = [{"x": p[0], "y": p[1]} for p in blob_drawing]
        
        # The blob polygon should be the square boundary, and the blob drawing should be in drawingData
        drawings_in_memory[drawing_id] = {
            "id": drawing_id,
            "layers": [
                {
                    "id": "default-square",
                    "polygon": square_polygon_objects,
                    "isVisible": True,  # Frontend expects isVisible, not visible
                    "color": "#3498db",  # Blue
                    "name": "Square Background",
                    "drawingData": []  # Empty drawing data
                },
                {
                    "id": "default-blob",
                    "polygon": square_polygon_objects,  # Use square as boundary
                    "isVisible": True,  # Frontend expects isVisible, not visible
                    "color": "#e74c3c",  # Red
                    "name": "Blob Drawing",
                    "brushSize": 3,
                    "drawingData": blob_drawing_objects  # The blob IS the drawing data
                }
            ],
            "created_at": None,
            "updated_at": None
        }
    return drawings_in_memory[drawing_id]


def update_drawing(drawing_id: str, drawing_data: dict):
    """
    Update a drawing in memory.
    
    Args:
        drawing_id: The unique identifier for the drawing
        drawing_data: The updated drawing data
    """
    drawings_in_memory[drawing_id] = drawing_data


def get_all_drawings() -> dict:
    """
    Get all drawings from memory.
    
    Returns:
        Dictionary with all drawings
    """
    return drawings_in_memory


def drawing_exists(drawing_id: str) -> bool:
    """
    Check if a drawing exists in memory.
    
    Args:
        drawing_id: The unique identifier for the drawing
        
    Returns:
        True if the drawing exists, False otherwise
    """
    return drawing_id in drawings_in_memory
