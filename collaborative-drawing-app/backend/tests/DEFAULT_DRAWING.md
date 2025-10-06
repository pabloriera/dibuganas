# Default Drawing Feature

## Overview

Every new drawing now automatically includes a **default template** with:
1. A blue square polygon (background layer)
2. A red blob drawing inside the square

This provides users with:
- Immediate visual feedback when they create a new drawing
- An example of how layers and drawings work
- A starting point they can build upon or clear

## Implementation Details

### Default Layers

When a new drawing is created in `get_drawing()` function, it includes:

#### Layer 1: Square Background
- **ID**: `default-square`
- **Color**: `#3498db` (blue)
- **Type**: Polygon layer
- **Coordinates**: 200x200 square centered at (400, 300)
  ```
  Top-left: (300, 200)
  Top-right: (500, 200)
  Bottom-right: (500, 400)
  Bottom-left: (300, 400)
  ```

#### Layer 2: Blob Drawing
- **ID**: `default-blob`
- **Color**: `#e74c3c` (red)
- **Type**: Drawing layer (polygon with many points)
- **Brush Size**: 3
- **Shape**: Organic blob shape with ~36 points creating a smooth curved form

### Code Location

**File**: `backend/drawings_db.py`  
**Function**: `get_drawing(drawing_id: str)`

The default drawing is created when:
- A user requests a drawing that doesn't exist yet
- The drawing ID is not found in memory
- No saved file exists for that drawing ID

### User Experience

1. **First Visit**: User opens any drawing URL (e.g., `/drawing/my-drawing`)
2. **Auto-Creation**: Drawing is created with default square and blob
3. **Immediate Feedback**: User sees something on the canvas right away
4. **Can Modify**: Users can:
   - Delete the default layers
   - Modify them
   - Hide them
   - Add new layers on top

### Coordinates & Sizing

The default drawing is designed for a typical canvas size:
- **Square**: 200x200 pixels
- **Center Point**: Approximately (400, 300)
- **Blob**: Fits inside the square with padding

This works well for most screen sizes and provides a good visual example.

### Testing

All tests have been updated to account for the default drawing:
- Unit tests verify 2 default layers are created
- Integration tests work with the default content
- Tests can clear or modify default layers as needed

**Total Tests**: 68 (all passing)
- Unit Tests: 50
- Integration Tests: 18

### Customization

To change the default drawing, modify the `get_drawing()` function in `backend/drawings_db.py`:

```python
# Modify square coordinates
square_polygon = [
    [x1, y1],  # Top-left
    [x2, y2],  # Top-right
    [x3, y3],  # Bottom-right
    [x4, y4]   # Bottom-left
]

# Modify blob points
blob_drawing = [
    [x1, y1], [x2, y2], ...  # As many points as needed
]

# Modify layer properties
{
    "id": "custom-id",
    "polygon": points,
    "visible": True,
    "color": "#hex-color",
    "name": "Layer Name",
    "brushSize": 3  # Optional
}
```

### Benefits

✅ **Better UX**: Users see something immediately instead of a blank canvas  
✅ **Example Content**: Shows how layers and drawing work  
✅ **Educational**: Demonstrates the app's capabilities  
✅ **Non-Intrusive**: Can be easily deleted or modified  
✅ **Performance**: No impact, created on-demand only  

### Future Enhancements

Potential improvements:
- [ ] Allow users to choose from multiple templates
- [ ] User preferences to disable default drawing
- [ ] More complex default examples (multiple shapes)
- [ ] Themed default drawings (holiday, seasonal, etc.)
- [ ] Tutorial overlay explaining the default elements
