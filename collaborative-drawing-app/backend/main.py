"""
FastAPI backend for collaborative drawing application.
Handles HTTP endpoints, WebSocket connections, and real-time synchronization.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
import asyncio
import json
from typing import Dict, List
from pathlib import Path

from backend.drawings_db import get_drawing, update_drawing, get_all_drawings, drawing_exists
from backend.persistence import (
    save_all_drawings_to_disk, 
    load_drawing_from_disk, 
    load_all_drawings_from_disk,
    ensure_data_directory
)

app = FastAPI(title="Collaborative Drawing App")

# Connection manager for WebSocket connections
class ConnectionManager:
    def __init__(self):
        # Dictionary: drawing_id -> list of active WebSocket connections
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, drawing_id: str):
        """Accept a new WebSocket connection for a specific drawing."""
        await websocket.accept()
        if drawing_id not in self.active_connections:
            self.active_connections[drawing_id] = []
        self.active_connections[drawing_id].append(websocket)
        print(f"Client connected to drawing '{drawing_id}'. Total connections: {len(self.active_connections[drawing_id])}")

    def disconnect(self, websocket: WebSocket, drawing_id: str):
        """Remove a WebSocket connection."""
        if drawing_id in self.active_connections:
            self.active_connections[drawing_id].remove(websocket)
            print(f"Client disconnected from drawing '{drawing_id}'. Remaining connections: {len(self.active_connections[drawing_id])}")
            if len(self.active_connections[drawing_id]) == 0:
                del self.active_connections[drawing_id]

    async def broadcast(self, message: str, drawing_id: str, exclude: WebSocket = None):
        """Broadcast a message to all connected clients for a specific drawing."""
        if drawing_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[drawing_id]:
                if connection != exclude:
                    try:
                        await connection.send_text(message)
                    except Exception as e:
                        print(f"Error sending message: {e}")
                        disconnected.append(connection)
            
            # Clean up disconnected clients
            for connection in disconnected:
                self.disconnect(connection, drawing_id)


manager = ConnectionManager()


# Background task for periodic saving
async def periodic_save_task():
    """Save all drawings to disk every 60 seconds."""
    while True:
        await asyncio.sleep(60)  # Wait 60 seconds
        drawings = get_all_drawings()
        if drawings:
            save_all_drawings_to_disk(drawings)
            print("Periodic save completed")


@app.on_event("startup")
async def startup_event():
    """Load drawings from disk and start periodic save task on startup."""
    ensure_data_directory()
    
    # Load existing drawings from disk
    loaded_drawings = load_all_drawings_from_disk()
    if loaded_drawings:
        # Update the in-memory database with loaded drawings
        from backend.drawings_db import drawings_in_memory
        drawings_in_memory.update(loaded_drawings)
        print(f"Loaded {len(loaded_drawings)} drawings from disk")
    
    # Start the periodic save task
    asyncio.create_task(periodic_save_task())
    print("Periodic save task started")


@app.on_event("shutdown")
async def shutdown_event():
    """Save all drawings to disk on shutdown."""
    drawings = get_all_drawings()
    if drawings:
        save_all_drawings_to_disk(drawings)
        print("Saved all drawings on shutdown")


# Serve static files (CSS, JS, assets)
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")


@app.get("/")
async def root():
    """Redirect to a default drawing."""
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Collaborative Drawing</title>
        <style>
            body { font-family: Arial, sans-serif; text-align: center; padding: 50px; }
            h1 { color: #333; }
            p { color: #666; margin: 20px 0; }
            a { color: #007bff; text-decoration: none; padding: 10px 20px; 
                border: 2px solid #007bff; border-radius: 5px; display: inline-block; }
            a:hover { background: #007bff; color: white; }
        </style>
    </head>
    <body>
        <h1>Collaborative Drawing App</h1>
        <p>Create or join a drawing by visiting a URL like:</p>
        <p><strong>http://localhost:8000/drawing/my-drawing-name</strong></p>
        <a href="/drawing/default">Go to Default Drawing</a>
    </body>
    </html>
    """)


@app.get("/drawing/{drawing_id}")
async def get_drawing_page(drawing_id: str):
    """Serve the drawing page for a specific drawing ID."""
    return FileResponse("frontend/index.html")


@app.get("/api/drawing/{drawing_id}")
async def get_drawing_data(drawing_id: str):
    """Get the current state of a drawing."""
    # First check if it's in memory
    if not drawing_exists(drawing_id):
        # Try to load from disk
        drawing_data = load_drawing_from_disk(drawing_id)
        if drawing_data:
            update_drawing(drawing_id, drawing_data)
        else:
            # Create a new empty drawing
            drawing_data = get_drawing(drawing_id)
    else:
        drawing_data = get_drawing(drawing_id)
    
    return drawing_data


@app.websocket("/ws/{drawing_id}")
async def websocket_endpoint(websocket: WebSocket, drawing_id: str):
    """WebSocket endpoint for real-time collaboration."""
    await manager.connect(websocket, drawing_id)
    
    # Send the current drawing state to the newly connected client
    drawing_data = get_drawing(drawing_id)
    await websocket.send_text(json.dumps({
        "type": "initial_state",
        "payload": drawing_data
    }))
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Update the drawing in memory
            current_drawing = get_drawing(drawing_id)
            
            # Handle different message types
            msg_type = message.get("type")
            payload = message.get("payload")
            
            if msg_type == "create_layer":
                current_drawing["layers"].append(payload)
            elif msg_type == "update_layer":
                # Update a specific layer
                layer_id = payload.get("id")
                for i, layer in enumerate(current_drawing["layers"]):
                    if layer.get("id") == layer_id:
                        current_drawing["layers"][i] = payload
                        break
            elif msg_type == "delete_layer":
                # Delete a layer
                layer_id = payload.get("id")
                current_drawing["layers"] = [
                    layer for layer in current_drawing["layers"] 
                    if layer.get("id") != layer_id
                ]
            elif msg_type == "draw_action":
                # Add a drawing action to a layer
                layer_id = payload.get("layerId")
                for layer in current_drawing["layers"]:
                    if layer.get("id") == layer_id:
                        if "drawingData" not in layer:
                            layer["drawingData"] = []
                        layer["drawingData"].append(payload.get("action"))
                        break
            
            # Update the drawing in memory
            update_drawing(drawing_id, current_drawing)
            
            # Broadcast the message to all other clients
            await manager.broadcast(data, drawing_id, exclude=websocket)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, drawing_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket, drawing_id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
