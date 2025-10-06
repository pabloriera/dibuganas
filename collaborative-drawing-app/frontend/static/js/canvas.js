/**
 * Canvas and drawing logic for the collaborative drawing application.
 * Handles layers, polygons, and drawing operations.
 */

class CanvasManager {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        
        // Drawing state - MUST be initialized before resizeCanvas() which calls redraw()
        this.layers = [];
        this.selectedLayer = null;
        this.mode = 'layer'; // 'layer' or 'draw'
        this.isDrawing = false;
        this.lastPoint = null;
        
        // Layer creation state
        this.isCreatingLayer = false;
        this.newLayerPolygon = [];
        
        // Node dragging state
        this.draggingNode = null;
        this.draggingNodeIndex = -1;
        this.lastActiveNodeIndex = -1; // Track the last active node for deletion
        
        // Polygon dragging state
        this.draggingPolygon = null;
        this.dragStartPoint = null;
        this.polygonOriginalPoints = null;
        
        // Drawing tool settings
        this.brushSize = 2;
        this.brushColor = '#000000';
        this.eraserMode = false;
        
        // Velocity tracking for dynamic brush sizing
        this.lastTimestamp = null;
        this.lastVelocity = 0;
        this.smoothedVelocity = 0;
        this.velocitySmoothingFactor = 0.3; // Lower = smoother but less responsive
        this.velocityScale = 0.05; // How much velocity affects brush size
        this.maxVelocityMultiplier = 4; // Maximum size multiplier (increased from 3 to 4)
        
        // Background color
        this.backgroundColor = '#000000'; // Default black
        
        // Resize canvas to fill the viewport (now that layers is initialized)
        this.resizeCanvas();
        window.addEventListener('resize', () => this.resizeCanvas());
        
        // Setup event listeners
        this.setupEventListeners();
    }
    
    resizeCanvas() {
        const toolbar = document.getElementById('toolbar');
        const infoPanel = document.getElementById('infoPanel');
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight - toolbar.offsetHeight - infoPanel.offsetHeight;
        this.redraw();
    }
    
    setupEventListeners() {
        // Mouse events
        this.canvas.addEventListener('mousedown', (e) => this.handlePointerDown(e));
        this.canvas.addEventListener('mousemove', (e) => this.handlePointerMove(e));
        this.canvas.addEventListener('mouseup', (e) => this.handlePointerUp(e));
        
        // Touch events
        this.canvas.addEventListener('touchstart', (e) => {
            e.preventDefault();
            const touch = e.touches[0];
            this.handlePointerDown(this.getTouchEvent(touch));
        });
        
        this.canvas.addEventListener('touchmove', (e) => {
            e.preventDefault();
            const touch = e.touches[0];
            this.handlePointerMove(this.getTouchEvent(touch));
        });
        
        this.canvas.addEventListener('touchend', (e) => {
            e.preventDefault();
            this.handlePointerUp(e);
        });
    }
    
    getTouchEvent(touch) {
        const rect = this.canvas.getBoundingClientRect();
        return {
            clientX: touch.clientX,
            clientY: touch.clientY,
            offsetX: touch.clientX - rect.left,
            offsetY: touch.clientY - rect.top
        };
    }
    
    handlePointerDown(e) {
        const point = { x: e.offsetX, y: e.offsetY };
        
        if (this.mode === 'layer') {
            if (this.isCreatingLayer) {
                // Add node to new polygon
                this.newLayerPolygon.push(point);
                this.redraw();
            } else {
                // Check if clicking on a node
                const nodeResult = this.findNodeAt(point);
                if (nodeResult) {
                    this.draggingNode = nodeResult.layer;
                    this.draggingNodeIndex = nodeResult.nodeIndex;
                    this.lastActiveNodeIndex = nodeResult.nodeIndex;
                    this.selectLayer(nodeResult.layer);
                    // Update UI to show active node
                    if (window.uiManager) {
                        window.uiManager.updateLayerIndicator();
                    }
                } else {
                    // Check if clicking inside a layer polygon
                    const layer = this.findLayerAt(point);
                    if (layer) {
                        this.selectLayer(layer);
                        // Start dragging the entire polygon
                        this.draggingPolygon = layer;
                        this.dragStartPoint = point;
                        this.polygonOriginalPoints = layer.polygon.map(p => ({...p}));
                        // Also save original drawing data for transformation
                        if (layer.drawingData && layer.drawingData.length > 0) {
                            this.originalDrawingData = layer.drawingData.map(action => ({
                                ...action,
                                from: action.from ? {...action.from} : null,
                                to: action.to ? {...action.to} : null
                            }));
                        } else {
                            this.originalDrawingData = null;
                        }
                    }
                }
            }
        } else if (this.mode === 'draw') {
            if (this.selectedLayer && this.isPointInPolygon(point, this.selectedLayer.polygon)) {
                this.isDrawing = true;
                this.lastPoint = point;
                // Reset velocity tracking for new stroke
                this.lastTimestamp = Date.now();
                this.smoothedVelocity = 0;
            }
        }
    }
    
    handlePointerMove(e) {
        const point = { x: e.offsetX, y: e.offsetY };
        
        if (this.draggingNode && this.draggingNodeIndex >= 0) {
            // Update node position
            this.draggingNode.polygon[this.draggingNodeIndex] = point;
            this.redraw();
            
            // Notify other clients
            if (window.sendMessage) {
                window.sendMessage({
                    type: 'update_layer',
                    payload: this.draggingNode
                });
            }
        } else if (this.draggingPolygon && this.dragStartPoint) {
            // Calculate drag offset
            const dx = point.x - this.dragStartPoint.x;
            const dy = point.y - this.dragStartPoint.y;
            
            // Update all polygon points
            for (let i = 0; i < this.draggingPolygon.polygon.length; i++) {
                this.draggingPolygon.polygon[i] = {
                    x: this.polygonOriginalPoints[i].x + dx,
                    y: this.polygonOriginalPoints[i].y + dy
                };
            }
            
            // Also transform all drawing data
            if (this.originalDrawingData && this.originalDrawingData.length > 0) {
                this.draggingPolygon.drawingData = this.originalDrawingData.map(action => ({
                    ...action,
                    from: action.from ? {
                        x: action.from.x + dx,
                        y: action.from.y + dy
                    } : null,
                    to: action.to ? {
                        x: action.to.x + dx,
                        y: action.to.y + dy
                    } : null
                }));
            }
            
            this.redraw();
        } else if (this.isDrawing && this.selectedLayer) {
            // Calculate velocity
            const currentTime = Date.now();
            const distance = Math.sqrt(
                Math.pow(point.x - this.lastPoint.x, 2) + 
                Math.pow(point.y - this.lastPoint.y, 2)
            );
            
            let velocity = 0;
            if (this.lastTimestamp) {
                const timeDelta = currentTime - this.lastTimestamp;
                if (timeDelta > 0) {
                    velocity = distance / timeDelta; // pixels per millisecond
                }
            }
            
            // Exponential smoothing filter
            this.smoothedVelocity = this.velocitySmoothingFactor * velocity + 
                                   (1 - this.velocitySmoothingFactor) * this.smoothedVelocity;
            
            // Map velocity to brush size with sqrt for saturation
            // Base size = brushSize, increases with velocity using sqrt for diminishing returns
            const velocityFactor = Math.sqrt(this.smoothedVelocity * this.velocityScale);
            const sizeMultiplier = 1 + Math.min(velocityFactor, this.maxVelocityMultiplier - 1);
            const dynamicSize = this.brushSize * sizeMultiplier;
            
            if (this.isEraser) {
                // Eraser mode: remove drawing data that intersects with eraser path
                // erasePath handles its own WebSocket notification
                this.erasePath(this.lastPoint, point, dynamicSize);
            } else {
                // Drawing mode: add new line
                this.drawLine(this.lastPoint, point, dynamicSize);
                
                // Add to drawing data
                const action = {
                    type: 'line',
                    from: this.lastPoint,
                    to: point,
                    color: this.brushColor,
                    size: dynamicSize
                };
                
                if (!this.selectedLayer.drawingData) {
                    this.selectedLayer.drawingData = [];
                }
                this.selectedLayer.drawingData.push(action);
                
                // Notify other clients about new drawing
                if (window.sendMessage) {
                    window.sendMessage({
                        type: 'draw_action',
                        payload: {
                            layerId: this.selectedLayer.id,
                            action: action
                        }
                    });
                }
            }
            
            // Update timestamp for next calculation
            this.lastTimestamp = currentTime;
            
            this.lastPoint = point;
        }
    }
    
    handlePointerUp(e) {
        // If we were dragging a polygon, notify other clients
        if (this.draggingPolygon) {
            if (window.sendMessage) {
                window.sendMessage({
                    type: 'update_layer',
                    payload: this.draggingPolygon
                });
            }
        }
        
        this.draggingNode = null;
        this.draggingNodeIndex = -1;
        this.draggingPolygon = null;
        this.dragStartPoint = null;
        this.polygonOriginalPoints = null;
        this.originalDrawingData = null;
        this.isDrawing = false;
        this.lastPoint = null;
        // Reset velocity tracking
        this.lastTimestamp = null;
        this.smoothedVelocity = 0;
    }
    
    drawLine(from, to, size = null) {
        if (!this.selectedLayer) return;
        
        // Use provided size or default brush size
        const lineSize = size !== null ? size : this.brushSize;
        
        this.ctx.save();
        
        // Clip to the selected layer's polygon
        this.clipToPolygon(this.selectedLayer.polygon);
        
        // Draw the line
        this.ctx.strokeStyle = this.brushColor;
        this.ctx.lineWidth = lineSize; // Use dynamic size
        this.ctx.lineCap = 'round';
        this.ctx.lineJoin = 'round';
        
        this.ctx.beginPath();
        this.ctx.moveTo(from.x, from.y);
        this.ctx.lineTo(to.x, to.y);
        this.ctx.stroke();
        
        this.ctx.restore();
    }
    
    erasePath(from, to, size) {
        if (!this.selectedLayer || !this.selectedLayer.drawingData) return;
        
        // Calculate eraser radius (half the size)
        const eraserRadius = size / 2;
        
        // Remove drawing actions that intersect with the eraser path
        this.selectedLayer.drawingData = this.selectedLayer.drawingData.filter(action => {
            if (action.type !== 'line') return true;
            
            // Check if the line segment intersects with the eraser path
            // Use distance from point to line segment algorithm
            const intersects = this.lineIntersectsEraser(
                action.from, action.to, from, to, eraserRadius
            );
            
            return !intersects;
        });
        
        // Redraw the canvas to show the erased content
        this.redraw();
        
        // Notify other clients about the updated drawing data
        if (window.sendMessage) {
            window.sendMessage({
                type: 'update_layer',
                payload: this.selectedLayer
            });
        }
    }
    
    lineIntersectsEraser(lineFrom, lineTo, eraserFrom, eraserTo, eraserRadius) {
        // Check if any point of the line is within eraser radius of any point on eraser path
        // Simplified: check distance from line midpoint to eraser path
        const lineMidX = (lineFrom.x + lineTo.x) / 2;
        const lineMidY = (lineFrom.y + lineTo.y) / 2;
        
        // Check distance to eraser start point
        const distToStart = Math.sqrt(
            Math.pow(lineMidX - eraserFrom.x, 2) + 
            Math.pow(lineMidY - eraserFrom.y, 2)
        );
        
        // Check distance to eraser end point
        const distToEnd = Math.sqrt(
            Math.pow(lineMidX - eraserTo.x, 2) + 
            Math.pow(lineMidY - eraserTo.y, 2)
        );
        
        // Check distance to eraser line segment
        const distToLine = this.pointToLineDistance(
            {x: lineMidX, y: lineMidY}, 
            eraserFrom, 
            eraserTo
        );
        
        // Line intersects if within eraser radius
        return distToStart <= eraserRadius || 
               distToEnd <= eraserRadius || 
               distToLine <= eraserRadius;
    }
    
    pointToLineDistance(point, lineStart, lineEnd) {
        const dx = lineEnd.x - lineStart.x;
        const dy = lineEnd.y - lineStart.y;
        const lengthSquared = dx * dx + dy * dy;
        
        if (lengthSquared === 0) {
            // Line is actually a point
            return Math.sqrt(
                Math.pow(point.x - lineStart.x, 2) + 
                Math.pow(point.y - lineStart.y, 2)
            );
        }
        
        // Calculate projection parameter
        let t = ((point.x - lineStart.x) * dx + (point.y - lineStart.y) * dy) / lengthSquared;
        t = Math.max(0, Math.min(1, t)); // Clamp to [0, 1]
        
        // Find closest point on line segment
        const closestX = lineStart.x + t * dx;
        const closestY = lineStart.y + t * dy;
        
        // Return distance to closest point
        return Math.sqrt(
            Math.pow(point.x - closestX, 2) + 
            Math.pow(point.y - closestY, 2)
        );
    }
    
    clipToPolygon(polygon) {
        if (polygon.length < 3) return;
        
        this.ctx.beginPath();
        this.ctx.moveTo(polygon[0].x, polygon[0].y);
        for (let i = 1; i < polygon.length; i++) {
            this.ctx.lineTo(polygon[i].x, polygon[i].y);
        }
        this.ctx.closePath();
        this.ctx.clip();
    }
    
    startNewLayer() {
        this.isCreatingLayer = true;
        this.newLayerPolygon = [];
    }
    
    finishNewLayer() {
        if (this.newLayerPolygon.length < 3) {
            alert('A polygon needs at least 3 points');
            return;
        }
        
        const layer = {
            id: 'layer_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9),
            polygon: [...this.newLayerPolygon],
            isVisible: true,
            drawingData: []
        };
        
        this.layers.push(layer);
        this.isCreatingLayer = false;
        this.newLayerPolygon = [];
        this.selectLayer(layer);
        this.redraw();
        
        // Notify other clients
        if (window.sendMessage) {
            window.sendMessage({
                type: 'create_layer',
                payload: layer
            });
        }
        
        return layer;
    }
    
    selectLayer(layer) {
        this.selectedLayer = layer;
        this.redraw();
        // Update UI indicator if UIManager exists
        if (window.uiManager) {
            window.uiManager.updateLayerIndicator();
        }
    }
    
    deleteNode() {
        // If creating a new layer, delete the last added point
        if (this.isCreatingLayer) {
            if (this.newLayerPolygon.length > 0) {
                this.newLayerPolygon.pop();
                this.redraw();
            }
            return;
        }
        
        if (!this.selectedLayer) {
            alert('No layer selected');
            return;
        }
        
        // If a specific node was recently active, delete that node
        if (this.lastActiveNodeIndex >= 0 && this.lastActiveNodeIndex < this.selectedLayer.polygon.length) {
            if (this.selectedLayer.polygon.length <= 3) {
                alert('Cannot delete node: minimum 3 points required for a polygon');
                return;
            }
            this.selectedLayer.polygon.splice(this.lastActiveNodeIndex, 1);
            this.lastActiveNodeIndex = -1;
            this.redraw();
            
            // Notify other clients
            if (window.sendMessage) {
                window.sendMessage({
                    type: 'update_layer',
                    payload: this.selectedLayer
                });
            }
        } else {
            // No specific node active - ask to delete entire polygon
            if (confirm('Delete the entire polygon?')) {
                this.deleteLayer(this.selectedLayer);
            }
        }
    }
    
    deleteLayer(layer) {
        const index = this.layers.indexOf(layer);
        if (index !== -1) {
            this.layers.splice(index, 1);
            if (this.selectedLayer === layer) {
                this.selectedLayer = null;
            }
            this.redraw();
            
            // Update UI layer list
            if (window.uiManager) {
                window.uiManager.updateLayerList();
            }
            
            // Notify other clients
            if (window.sendMessage) {
                window.sendMessage({
                    type: 'delete_layer',
                    payload: { id: layer.id }
                });
            }
        }
    }
    
    toggleLayerVisibility(layerIndex) {
        if (layerIndex >= 0 && layerIndex < this.layers.length) {
            this.layers[layerIndex].isVisible = !this.layers[layerIndex].isVisible;
            this.redraw();
            
            // Notify other clients
            if (window.sendMessage) {
                window.sendMessage({
                    type: 'update_layer',
                    payload: this.layers[layerIndex]
                });
            }
        }
    }
    
    selectLayerByIndex(layerIndex) {
        if (layerIndex >= 0 && layerIndex < this.layers.length) {
            this.selectLayer(this.layers[layerIndex]);
        }
    }
    
    redraw() {
        // Clear canvas and fill with background color
        this.ctx.fillStyle = this.backgroundColor;
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
        
        // Safety check: ensure this.layers is an array
        if (!Array.isArray(this.layers)) {
            console.error('redraw() called but this.layers is not an array:', this.layers);
            this.layers = [];
            return;
        }
        
        // Draw all visible layers
        for (const layer of this.layers) {
            if (!layer.isVisible) continue;
            
            // Draw the polygon outline
            this.drawPolygon(layer.polygon, layer === this.selectedLayer);
            
            // Draw the drawing data within the layer
            if (layer.drawingData && layer.drawingData.length > 0) {
                this.ctx.save();
                this.clipToPolygon(layer.polygon);
                
                for (const action of layer.drawingData) {
                    if (action.type === 'line') {
                        this.ctx.strokeStyle = action.color;
                        this.ctx.lineWidth = action.size;
                        this.ctx.lineCap = 'round';
                        this.ctx.lineJoin = 'round';
                        
                        this.ctx.beginPath();
                        this.ctx.moveTo(action.from.x, action.from.y);
                        this.ctx.lineTo(action.to.x, action.to.y);
                        this.ctx.stroke();
                    }
                }
                
                this.ctx.restore();
            }
        }
        
        // Draw new polygon being created
        if (this.isCreatingLayer && this.newLayerPolygon.length > 0) {
            this.drawPolygon(this.newLayerPolygon, true, true);
        }
    }
    
    drawPolygon(polygon, isSelected = false, isBeingCreated = false) {
        if (polygon.length === 0) return;
        
        this.ctx.save();
        
        // Draw polygon outline
        this.ctx.strokeStyle = isSelected ? '#667eea' : '#999';
        this.ctx.lineWidth = isSelected ? 3 : 2;
        this.ctx.setLineDash(isBeingCreated ? [5, 5] : []);
        
        this.ctx.beginPath();
        this.ctx.moveTo(polygon[0].x, polygon[0].y);
        for (let i = 1; i < polygon.length; i++) {
            this.ctx.lineTo(polygon[i].x, polygon[i].y);
        }
        if (!isBeingCreated) {
            this.ctx.closePath();
        }
        this.ctx.stroke();
        
        // Draw nodes
        this.ctx.setLineDash([]);
        for (let i = 0; i < polygon.length; i++) {
            const point = polygon[i];
            const isActiveNode = isSelected && this.lastActiveNodeIndex === i;
            const nodeSize = isActiveNode ? 9 : 6; // Make active node larger
            
            this.ctx.fillStyle = isSelected ? '#667eea' : '#999';
            this.ctx.strokeStyle = isActiveNode ? '#ffd700' : 'white'; // Gold border for active node
            this.ctx.lineWidth = isActiveNode ? 3 : 2;
            
            this.ctx.beginPath();
            this.ctx.arc(point.x, point.y, nodeSize, 0, Math.PI * 2);
            this.ctx.fill();
            this.ctx.stroke();
        }
        
        this.ctx.restore();
    }
    
    findNodeAt(point, tolerance = 10) {
        for (const layer of this.layers) {
            for (let i = 0; i < layer.polygon.length; i++) {
                const node = layer.polygon[i];
                const dist = Math.sqrt(
                    Math.pow(point.x - node.x, 2) + 
                    Math.pow(point.y - node.y, 2)
                );
                if (dist <= tolerance) {
                    return { layer, nodeIndex: i };
                }
            }
        }
        return null;
    }
    
    findLayerAt(point) {
        // Check from top layer to bottom
        for (let i = this.layers.length - 1; i >= 0; i--) {
            const layer = this.layers[i];
            if (this.isPointInPolygon(point, layer.polygon)) {
                return layer;
            }
        }
        return null;
    }
    
    isPointInPolygon(point, polygon) {
        if (polygon.length < 3) return false;
        
        let inside = false;
        for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
            const xi = polygon[i].x, yi = polygon[i].y;
            const xj = polygon[j].x, yj = polygon[j].y;
            
            const intersect = ((yi > point.y) !== (yj > point.y))
                && (point.x < (xj - xi) * (point.y - yi) / (yj - yi) + xi);
            if (intersect) inside = !inside;
        }
        
        return inside;
    }
    
    loadState(state) {
        if (state && state.layers) {
            // Ensure layers is actually an array
            if (Array.isArray(state.layers)) {
                this.layers = state.layers;
                console.log('Loaded', this.layers.length, 'layers');
            } else {
                console.error('state.layers is not an array:', state.layers);
                this.layers = [];
            }
            // Load background color if present
            if (state.backgroundColor) {
                this.backgroundColor = state.backgroundColor;
            }
            this.redraw();
        } else {
            console.warn('loadState called with invalid state:', state);
        }
    }
    
    setBackgroundColor(color) {
        this.backgroundColor = color;
        this.redraw();
    }
}

// Export to global scope
window.CanvasManager = CanvasManager;
