/**
 * Main application entry point.
 * Initializes the application and sets up keyboard shortcuts.
 */

// Global variables
let canvasManager;
let uiManager;
let wsClient;
let drawingId;

// Extract drawing ID from URL
function getDrawingIdFromUrl() {
    const pathParts = window.location.pathname.split('/');
    const drawingIndex = pathParts.indexOf('drawing');
    if (drawingIndex !== -1 && pathParts[drawingIndex + 1]) {
        return pathParts[drawingIndex + 1];
    }
    return 'default';
}

// Initialize the application
function init() {
    console.log('Initializing collaborative drawing app...');
    
    // Get drawing ID from URL
    drawingId = getDrawingIdFromUrl();
    console.log('Drawing ID:', drawingId);
    
    // Initialize canvas manager
    canvasManager = new CanvasManager('canvas');
    window.canvasManager = canvasManager;
    
    // Initialize UI manager
    uiManager = new UIManager(canvasManager);
    window.uiManager = uiManager;
    
    // Initialize WebSocket client
    wsClient = new WebSocketClient(drawingId, canvasManager);
    window.wsClient = wsClient;
    
    // Set up global sendMessage function for canvas manager
    window.sendMessage = (message) => {
        wsClient.sendMessage(message);
    };
    
    // Setup keyboard shortcuts
    setupKeyboardShortcuts();
    
    console.log('Application initialized successfully');
}

// Setup keyboard shortcuts
function setupKeyboardShortcuts() {
    document.addEventListener('keydown', (e) => {
        // Ignore if typing in an input field
        if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') {
            return;
        }
        
        // Ignore if any modifier keys are pressed (Ctrl, Cmd, Alt)
        // This allows browser shortcuts like Ctrl+R to work normally
        if (e.ctrlKey || e.metaKey || e.altKey) {
            return;
        }
        
        // Number keys (1-9) - Select layer
        if (e.key >= '1' && e.key <= '9') {
            const layerIndex = parseInt(e.key) - 1;
            canvasManager.selectLayerByIndex(layerIndex);
            uiManager.updateLayerList();
            e.preventDefault();
        }
        
        // QWERTY row - Toggle layer visibility
        const qwertyKeys = ['q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p'];
        const keyIndex = qwertyKeys.indexOf(e.key.toLowerCase());
        if (keyIndex !== -1) {
            canvasManager.toggleLayerVisibility(keyIndex);
            uiManager.updateLayerList();
            e.preventDefault();
        }
        
        // Escape - Cancel current operation
        if (e.key === 'Escape') {
            if (canvasManager.isCreatingLayer) {
                canvasManager.isCreatingLayer = false;
                canvasManager.newLayerPolygon = [];
                canvasManager.redraw();
                document.getElementById('addLayerBtn').classList.remove('active');
            }
            e.preventDefault();
        }
        
        // Enter - Finish polygon
        if (e.key === 'Enter') {
            if (canvasManager.isCreatingLayer) {
                uiManager.finishPolygon();
            }
            e.preventDefault();
        }
        
        // Spacebar - Toggle between draw and layer mode
        if (e.key === ' ') {
            const newMode = canvasManager.mode === 'draw' ? 'layer' : 'draw';
            uiManager.setMode(newMode);
            e.preventDefault();
        }
        
        // X key - Delete node/erase
        if (e.key.toLowerCase() === 'x') {
            if (canvasManager.mode === 'layer') {
                // In layer mode: delete node
                uiManager.deleteNode();
            } else if (canvasManager.mode === 'draw') {
                // In draw mode: toggle eraser
                canvasManager.isEraser = !canvasManager.isEraser;
                document.getElementById('eraserBtn').classList.toggle('active');
                if (canvasManager.isEraser) {
                    document.querySelectorAll('.color-btn').forEach(b => b.classList.remove('active'));
                }
            }
            e.preventDefault();
        }
        
        // N key - New layer
        if (e.key.toLowerCase() === 'n' && canvasManager.mode === 'layer') {
            uiManager.startNewLayer();
            e.preventDefault();
        }
        
        // Delete/Backspace - Delete node (in layer mode)
        if ((e.key === 'Delete' || e.key === 'Backspace') && canvasManager.mode === 'layer') {
            uiManager.deleteNode();
            e.preventDefault();
        }
        
        // E key - Toggle eraser (kept for backwards compatibility)
        if (e.key.toLowerCase() === 'e' && canvasManager.mode === 'draw') {
            canvasManager.isEraser = !canvasManager.isEraser;
            document.getElementById('eraserBtn').classList.toggle('active');
            if (canvasManager.isEraser) {
                document.querySelectorAll('.color-btn').forEach(b => b.classList.remove('active'));
            }
            e.preventDefault();
        }
        
        // [ and ] keys - Decrease/increase brush size
        if (e.key === '[' && canvasManager.mode === 'draw') {
            canvasManager.brushSize = Math.max(1, canvasManager.brushSize - 1);
            e.preventDefault();
        }
        if (e.key === ']' && canvasManager.mode === 'draw') {
            canvasManager.brushSize = Math.min(50, canvasManager.brushSize + 1);
            e.preventDefault();
        }
    });
}

// Wait for DOM to be ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}

// Handle page unload
window.addEventListener('beforeunload', () => {
    if (wsClient) {
        wsClient.disconnect();
    }
});

// Export to global scope for debugging
window.app = {
    canvasManager,
    uiManager,
    wsClient,
    drawingId
};
