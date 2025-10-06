/**
 * UI Manager for handling toolbar interactions and mode switching.
 */

class UIManager {
    constructor(canvasManager) {
        this.canvasManager = canvasManager;
        
        // Get UI elements
        this.layerModeBtn = document.getElementById('layerModeBtn');
        this.drawModeBtn = document.getElementById('drawModeBtn');
        this.layerTools = document.getElementById('layerTools');
        this.drawTools = document.getElementById('drawTools');
        this.addLayerBtn = document.getElementById('addLayerBtn');
        this.deleteNodeBtn = document.getElementById('deleteNodeBtn');
        this.finishPolygonBtn = document.getElementById('finishPolygonBtn');
        this.modeIndicator = document.getElementById('modeIndicator');
        this.layerIndicator = document.getElementById('layerIndicator');
        this.layerList = document.getElementById('layerList');
        this.eraserBtn = document.getElementById('eraserBtn');
        
        // Color picker elements
        this.addColorBtn = document.getElementById('addColorBtn');
        this.colorPickerModal = document.getElementById('colorPickerModal');
        this.colorCanvas = document.getElementById('colorCanvas');
        this.hexInput = document.getElementById('hexInput');
        this.confirmColorBtn = document.getElementById('confirmColorBtn');
        this.cancelColorBtn = document.getElementById('cancelColorBtn');
        
        this.setupEventListeners();
        this.setupColorPicker();
        this.updateLayerList();
    }
    
    setupEventListeners() {
        // Mode buttons
        this.layerModeBtn.addEventListener('click', () => this.setMode('layer'));
        this.drawModeBtn.addEventListener('click', () => this.setMode('draw'));
        
        // Layer tools
        this.addLayerBtn.addEventListener('click', () => this.startNewLayer());
        this.deleteNodeBtn.addEventListener('click', () => this.deleteNode());
        this.finishPolygonBtn.addEventListener('click', () => this.finishPolygon());
        
        // Drawing tool size buttons
        document.querySelectorAll('.size-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                document.querySelectorAll('.size-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                this.canvasManager.brushSize = parseInt(btn.dataset.size);
            });
        });
        
        // Color buttons
        document.querySelectorAll('.color-btn').forEach(btn => {
            if (btn.dataset.color) {
                btn.addEventListener('click', (e) => {
                    document.querySelectorAll('.color-btn').forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');
                    this.canvasManager.brushColor = btn.dataset.color;
                    this.canvasManager.isEraser = false;
                    this.eraserBtn.classList.remove('active');
                });
            }
        });
        
        // Eraser button
        this.eraserBtn.addEventListener('click', () => {
            this.canvasManager.isEraser = !this.canvasManager.isEraser;
            this.eraserBtn.classList.toggle('active');
            if (this.canvasManager.isEraser) {
                document.querySelectorAll('.color-btn').forEach(b => b.classList.remove('active'));
            }
        });
        
        // Add color button
        this.addColorBtn.addEventListener('click', () => this.showColorPicker());
        this.confirmColorBtn.addEventListener('click', () => this.confirmColor());
        this.cancelColorBtn.addEventListener('click', () => this.hideColorPicker());
        
        // Background color button
        const backgroundColorBtn = document.getElementById('backgroundColorBtn');
        if (backgroundColorBtn) {
            backgroundColorBtn.addEventListener('click', () => this.showBackgroundColorModal());
        }
        
        // Background color modal
        const closeBgColorModal = document.getElementById('closeBgColorModal');
        if (closeBgColorModal) {
            closeBgColorModal.addEventListener('click', () => this.hideBackgroundColorModal());
        }
        
        // Background color buttons
        document.querySelectorAll('.bg-color-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const color = btn.dataset.color;
                this.canvasManager.setBackgroundColor(color);
                this.hideBackgroundColorModal();
            });
        });
    }
    
    setupColorPicker() {
        const ctx = this.colorCanvas.getContext('2d');
        const width = this.colorCanvas.width;
        const height = this.colorCanvas.height;
        const centerX = width / 2;
        const centerY = height / 2;
        const radius = Math.min(width, height) / 2 - 10;
        
        this.drawColorWheel(ctx, centerX, centerY, radius);
        
        // Click to select color
        this.colorCanvas.addEventListener('click', (e) => {
            const rect = this.colorCanvas.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            const imageData = ctx.getImageData(x, y, 1, 1);
            const [r, g, b, a] = imageData.data;
            
            // Only select if clicking on the wheel (not transparent)
            if (a > 0) {
                const hex = this.rgbToHex(r, g, b);
                this.hexInput.value = hex;
                
                // Show preview
                this.updateColorPreview(hex);
            }
        });
        
        // Also allow manual hex input
        this.hexInput.addEventListener('input', (e) => {
            const hex = e.target.value;
            if (/^#[0-9A-F]{6}$/i.test(hex)) {
                this.updateColorPreview(hex);
            }
        });
    }
    
    drawColorWheel(ctx, centerX, centerY, radius) {
        // Clear canvas
        ctx.clearRect(0, 0, this.colorCanvas.width, this.colorCanvas.height);
        
        // Draw color wheel with saturation gradient
        for (let angle = 0; angle < 360; angle += 0.5) {
            for (let r = 0; r < radius; r += 1) {
                const hue = angle;
                const saturation = (r / radius) * 70 + 30; // 30% to 100% saturation
                const lightness = 60; // Medium lightness for better colors
                
                ctx.fillStyle = `hsl(${hue}, ${saturation}%, ${lightness}%)`;
                
                const rad = (angle * Math.PI) / 180;
                const x = centerX + r * Math.cos(rad);
                const y = centerY + r * Math.sin(rad);
                
                ctx.fillRect(x, y, 2, 2);
            }
        }
        
        // Draw white center circle for lighter colors
        const innerRadius = radius * 0.3;
        ctx.beginPath();
        ctx.arc(centerX, centerY, innerRadius, 0, Math.PI * 2);
        const gradient = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, innerRadius);
        gradient.addColorStop(0, 'white');
        gradient.addColorStop(1, 'rgba(255, 255, 255, 0)');
        ctx.fillStyle = gradient;
        ctx.fill();
        
        // Draw border
        ctx.beginPath();
        ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
        ctx.strokeStyle = '#666';
        ctx.lineWidth = 2;
        ctx.stroke();
    }
    
    updateColorPreview(hex) {
        // Update the hex input if not already set
        if (this.hexInput.value.toUpperCase() !== hex.toUpperCase()) {
            this.hexInput.value = hex;
        }
        
        // Update preview (if we add a preview element)
        const preview = document.getElementById('colorPreview');
        if (preview) {
            preview.style.backgroundColor = hex;
        }
    }
    
    rgbToHex(r, g, b) {
        return '#' + [r, g, b].map(x => {
            const hex = x.toString(16);
            return hex.length === 1 ? '0' + hex : hex;
        }).join('');
    }
    
    showColorPicker() {
        this.colorPickerModal.style.display = 'flex';
        // Set current color as default
        this.hexInput.value = this.canvasManager.brushColor;
        this.updateColorPreview(this.canvasManager.brushColor);
    }
    
    hideColorPicker() {
        this.colorPickerModal.style.display = 'none';
    }
    
    showBackgroundColorModal() {
        const modal = document.getElementById('backgroundColorModal');
        if (modal) {
            modal.style.display = 'flex';
        }
    }
    
    hideBackgroundColorModal() {
        const modal = document.getElementById('backgroundColorModal');
        if (modal) {
            modal.style.display = 'none';
        }
    }
    
    confirmColor() {
        const color = this.hexInput.value;
        if (/^#[0-9A-F]{6}$/i.test(color)) {
            // Add new color button
            const colorBtn = document.createElement('button');
            colorBtn.className = 'color-btn';
            colorBtn.dataset.color = color;
            colorBtn.style.backgroundColor = color;
            colorBtn.title = color;
            
            colorBtn.addEventListener('click', (e) => {
                document.querySelectorAll('.color-btn').forEach(b => b.classList.remove('active'));
                colorBtn.classList.add('active');
                this.canvasManager.brushColor = color;
                this.canvasManager.isEraser = false;
                this.eraserBtn.classList.remove('active');
            });
            
            // Insert before the add button
            this.addColorBtn.parentElement.insertBefore(colorBtn, this.addColorBtn);
            
            // Select the new color
            document.querySelectorAll('.color-btn').forEach(b => b.classList.remove('active'));
            colorBtn.classList.add('active');
            this.canvasManager.brushColor = color;
            
            this.hideColorPicker();
        } else {
            alert('Invalid color format. Please use hex format like #FF0000');
        }
    }
    
    setMode(mode) {
        this.canvasManager.mode = mode;
        
        // Update button states
        this.layerModeBtn.classList.toggle('active', mode === 'layer');
        this.drawModeBtn.classList.toggle('active', mode === 'draw');
        
        // Show/hide tool sections
        this.layerTools.style.display = mode === 'layer' ? 'flex' : 'none';
        this.drawTools.style.display = mode === 'draw' ? 'flex' : 'none';
        
        // Update mode indicator
        this.modeIndicator.textContent = mode === 'layer' ? 'Mode: Layers' : 'Mode: Draw';
        
        // Update cursor
        this.canvasManager.canvas.style.cursor = mode === 'draw' ? 'crosshair' : 'default';
    }
    
    startNewLayer() {
        if (this.canvasManager.isCreatingLayer) {
            // Already creating, do nothing or cancel
            return;
        }
        this.canvasManager.startNewLayer();
        this.addLayerBtn.classList.add('active');
    }
    
    deleteNode() {
        this.canvasManager.deleteNode();
    }
    
    finishPolygon() {
        const layer = this.canvasManager.finishNewLayer();
        if (layer) {
            this.updateLayerList();
        }
        this.addLayerBtn.classList.remove('active');
    }
    
    updateLayerList() {
        this.layerList.innerHTML = '';
        
        this.canvasManager.layers.forEach((layer, index) => {
            const layerItem = document.createElement('div');
            layerItem.className = 'layer-item';
            layerItem.textContent = (index + 1).toString();
            
            if (layer === this.canvasManager.selectedLayer) {
                layerItem.classList.add('selected');
            }
            
            if (!layer.isVisible) {
                layerItem.classList.add('hidden');
            }
            
            layerItem.addEventListener('click', () => {
                this.canvasManager.selectLayer(layer);
                this.updateLayerList();
                this.updateLayerIndicator();
            });
            
            this.layerList.appendChild(layerItem);
        });
        
        this.updateLayerIndicator();
    }
    
    updateLayerIndicator() {
        if (this.canvasManager.selectedLayer) {
            const index = this.canvasManager.layers.indexOf(this.canvasManager.selectedLayer);
            const layer = this.canvasManager.selectedLayer;
            const nodeCount = layer.polygon.length;
            const visibility = layer.isVisible ? '👁' : '🚫';
            const activeNode = this.canvasManager.lastActiveNodeIndex >= 0 ? ` | Active Node: ${this.canvasManager.lastActiveNodeIndex + 1}` : '';
            this.layerIndicator.textContent = `Layer: ${index + 1} ${visibility} | Nodes: ${nodeCount}${activeNode}`;
        } else {
            this.layerIndicator.textContent = 'No layer selected';
        }
    }
}

// Export to global scope
window.UIManager = UIManager;
