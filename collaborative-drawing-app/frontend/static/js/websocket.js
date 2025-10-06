/**
 * WebSocket client for real-time collaboration.
 * Handles communication with the backend server.
 */

class WebSocketClient {
    constructor(drawingId, canvasManager) {
        this.drawingId = drawingId;
        this.canvasManager = canvasManager;
        this.ws = null;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        this.reconnectDelay = 2000;
        
        this.connect();
    }
    
    connect() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/${this.drawingId}`;
        
        console.log('Connecting to WebSocket:', wsUrl);
        
        try {
            this.ws = new WebSocket(wsUrl);
            
            this.ws.onopen = () => {
                console.log('WebSocket connected');
                this.reconnectAttempts = 0;
            };
            
            this.ws.onmessage = (event) => {
                this.handleMessage(event.data);
            };
            
            this.ws.onerror = (error) => {
                console.error('WebSocket error:', error);
            };
            
            this.ws.onclose = () => {
                console.log('WebSocket disconnected');
                this.attemptReconnect();
            };
        } catch (error) {
            console.error('Failed to create WebSocket:', error);
            this.attemptReconnect();
        }
    }
    
    attemptReconnect() {
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`);
            setTimeout(() => this.connect(), this.reconnectDelay);
        } else {
            console.error('Max reconnection attempts reached');
            alert('Connection lost. Please refresh the page.');
        }
    }
    
    handleMessage(data) {
        try {
            const message = JSON.parse(data);
            const type = message.type;
            const payload = message.payload;
            
            console.log('Received message:', type, payload);
            
            switch (type) {
                case 'initial_state':
                    // Load the initial drawing state
                    this.canvasManager.loadState(payload);
                    break;
                    
                case 'create_layer':
                    // Another client created a new layer
                    const existingLayer = this.canvasManager.layers.find(l => l.id === payload.id);
                    if (!existingLayer) {
                        this.canvasManager.layers.push(payload);
                        this.canvasManager.redraw();
                        
                        // Update layer list UI
                        if (window.uiManager) {
                            window.uiManager.updateLayerList();
                        }
                    }
                    break;
                    
                case 'update_layer':
                    // Another client updated a layer
                    const layerIndex = this.canvasManager.layers.findIndex(l => l.id === payload.id);
                    if (layerIndex !== -1) {
                        this.canvasManager.layers[layerIndex] = payload;
                        this.canvasManager.redraw();
                        
                        // Update layer list UI
                        if (window.uiManager) {
                            window.uiManager.updateLayerList();
                        }
                    }
                    break;
                    
                case 'delete_layer':
                    // Another client deleted a layer
                    const deleteIndex = this.canvasManager.layers.findIndex(l => l.id === payload.id);
                    if (deleteIndex !== -1) {
                        this.canvasManager.layers.splice(deleteIndex, 1);
                        this.canvasManager.redraw();
                        
                        // Update layer list UI
                        if (window.uiManager) {
                            window.uiManager.updateLayerList();
                        }
                    }
                    break;
                    
                case 'draw_action':
                    // Another client drew something
                    const layer = this.canvasManager.layers.find(l => l.id === payload.layerId);
                    if (layer) {
                        if (!layer.drawingData) {
                            layer.drawingData = [];
                        }
                        layer.drawingData.push(payload.action);
                        this.canvasManager.redraw();
                    }
                    break;
                    
                default:
                    console.warn('Unknown message type:', type);
            }
        } catch (error) {
            console.error('Error handling message:', error);
        }
    }
    
    sendMessage(message) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(message));
        } else {
            console.warn('WebSocket not connected, cannot send message');
        }
    }
    
    disconnect() {
        if (this.ws) {
            this.ws.close();
        }
    }
}

// Export to global scope
window.WebSocketClient = WebSocketClient;
