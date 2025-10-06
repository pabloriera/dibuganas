# Quick Start Guide

## Installation

1. Navigate to the project directory:
```bash
cd collaborative-drawing-app
```

2. Create and activate a virtual environment:
```bash
python3.10 -m venv venv    # Use Python 3.10+
source venv/bin/activate  # On Linux/macOS
# OR
.\venv\Scripts\activate   # On Windows
```

3. Install dependencies:
```bash
pip install -r backend/requirements.txt
```

## Running the Application

From the project root directory:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Then open your browser to:
- http://localhost:8000/ (home page)
- http://localhost:8000/drawing/my-drawing (specific drawing room)

## Quick Tips

### Keyboard Shortcuts
- **Spacebar** - Toggle between draw and layer mode
- **X** - In draw mode: toggle eraser / In layer mode: delete node or polygon
- **Enter** - Close/finish polygon
- **N** - New layer (in layer mode)
- **1-9** - Select layer by number
- **Q,W,E...** - Toggle layer visibility
- **[/]** - Decrease/increase brush size
- **Esc** - Cancel current operation
- **Delete/Backspace** - Delete node (in layer mode)

### Basic Workflow
1. Press **Spacebar** to enter layer mode
2. Click **+** button to start a new polygon
3. Click to add points, drag to move them
4. Press **Enter** to finish the polygon
5. Press **Spacebar** to return to draw mode
6. Draw inside your layer!

Enjoy! 🎨
