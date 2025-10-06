# Velocity & Background Color Updates

**Date:** October 5, 2025  
**Updates:** Increased velocity effect + Background color selector

## Changes Summary

### 1. ✅ Increased Velocity Multiplier (3x → 4x)

**File Modified:** `frontend/static/js/canvas.js`

**Change:**
```javascript
// Old:
this.maxVelocityMultiplier = 3; // Maximum size multiplier

// New:
this.maxVelocityMultiplier = 4; // Maximum size multiplier (increased from 3 to 4)
```

**Effect:**
- Faster drawing strokes now get **more dramatic size increase**
- Maximum brush size increased from 3x to 4x base size
- More expressive drawing with wider dynamic range

**Example (with base size = 2px):**
| Speed | Old Max | New Max |
|-------|---------|---------|
| Slow | 2px | 2px |
| Fast | 6px (3x) | **8px (4x)** |

---

### 2. ✅ Background Color Selector

#### A. Canvas Background Color Support

**File Modified:** `frontend/static/js/canvas.js`

**Added State:**
```javascript
// Background color
this.backgroundColor = '#000000'; // Default black
```

**Updated `redraw()` Method:**
```javascript
redraw() {
    // Clear canvas and fill with background color
    this.ctx.fillStyle = this.backgroundColor;
    this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
    
    // ... rest of drawing code
}
```

**New Method:**
```javascript
setBackgroundColor(color) {
    this.backgroundColor = color;
    this.redraw();
}
```

**Updated `loadState()` Method:**
```javascript
loadState(state) {
    // ... existing code ...
    
    // Load background color if present
    if (state.backgroundColor) {
        this.backgroundColor = state.backgroundColor;
    }
    this.redraw();
}
```

#### B. Background Color Button in Toolbar

**File Modified:** `frontend/index.html`

**Added Button:**
```html
<!-- Background Color -->
<div class="tool-group">
    <button id="backgroundColorBtn" class="tool-btn" title="Change Background Color">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
            <circle cx="8.5" cy="8.5" r="1.5" fill="currentColor"/>
            <polyline points="21 15 16 10 5 21"/>
        </svg>
    </button>
</div>
```

**Position:** Added in draw tools section, after the eraser button

#### C. Background Color Modal

**File Modified:** `frontend/index.html`

**Added Modal:**
```html
<!-- Background Color Modal -->
<div id="backgroundColorModal" class="modal" style="display: none;">
    <div class="modal-content">
        <h3>Choose Background Color</h3>
        <div style="display: flex; flex-direction: column; gap: 15px; align-items: center; padding: 20px;">
            <div class="tool-group" style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px;">
                <button class="bg-color-btn" data-color="#000000" ... >Black</button>
                <button class="bg-color-btn" data-color="#FFFFFF" ... >White</button>
                <button class="bg-color-btn" data-color="#2C3E50" ... >Dark Gray</button>
                <button class="bg-color-btn" data-color="#ECF0F1" ... >Light Gray</button>
                <button class="bg-color-btn" data-color="#E74C3C" ... >Red</button>
                <button class="bg-color-btn" data-color="#3498DB" ... >Blue</button>
                <button class="bg-color-btn" data-color="#2ECC71" ... >Green</button>
                <button class="bg-color-btn" data-color="#F39C12" ... >Orange</button>
            </div>
            <button id="closeBgColorModal" class="tool-btn">Close</button>
        </div>
    </div>
</div>
```

**Features:**
- 8 preset colors in a 4x2 grid
- Large 60x60px color buttons
- Clean, simple interface
- Easy to dismiss

#### D. UI Manager Updates

**File Modified:** `frontend/static/js/ui.js`

**Added Event Listeners (in `setupEventListeners()`):**
```javascript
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
```

**Added Methods:**
```javascript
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
```

## Available Background Colors

| Color | Hex Code | Use Case |
|-------|----------|----------|
| **Black** | `#000000` | Default, high contrast |
| **White** | `#FFFFFF` | Light backgrounds, sketching |
| **Dark Gray** | `#2C3E50` | Softer than black |
| **Light Gray** | `#ECF0F1` | Neutral background |
| **Red** | `#E74C3C` | Creative, warm |
| **Blue** | `#3498DB` | Professional, cool |
| **Green** | `#2ECC71` | Natural, calming |
| **Orange** | `#F39C12` | Energetic, warm |

## User Experience

### How to Use Background Color:

1. **Open Modal**:
   - Look for the background color button (📷 icon) in the toolbar
   - Click it to open the color selection modal

2. **Choose Color**:
   - Click any of the 8 color swatches
   - Background changes immediately
   - Modal closes automatically

3. **Close Modal**:
   - Click "Close" button
   - Or select a color (auto-closes)

### Visual Feedback:
- ✅ Instant preview - background updates immediately
- ✅ Large color buttons - easy to click
- ✅ Clear labels - know what you're selecting
- ✅ Auto-close - streamlined workflow

## Technical Details

### Background Rendering
- Background color applied on every `redraw()`
- Uses `fillRect()` to cover entire canvas
- Drawn **before** layers, so layers appear on top
- Supports any hex color value

### State Management
- Background color stored in `canvasManager.backgroundColor`
- Default: `#000000` (black)
- Persists in drawing state (via `loadState()`)
- Can be extended to sync across clients via WebSocket

### Performance
- **Zero overhead**: Single `fillRect()` call per frame
- Same performance as clearing canvas
- No impact on drawing speed

## Benefits

### Velocity Increase (3x → 4x)
✅ **More expressive strokes** - Wider dynamic range  
✅ **Better for sketching** - Bold gestural lines  
✅ **Natural feel** - Matches real drawing tools  
✅ **Still smooth** - Exponential filter prevents jitter

### Background Color Selector
✅ **Versatile** - Works for any art style  
✅ **Quick access** - One click to change  
✅ **No typing** - Visual selection  
✅ **Professional** - 8 carefully chosen colors  
✅ **Expandable** - Easy to add more colors

## Future Enhancements

### Velocity System
- [ ] User-adjustable velocity sensitivity slider
- [ ] Per-tool velocity profiles (brush vs pen)
- [ ] Velocity visualization (show current speed)

### Background Color
- [ ] Custom color picker (like brush color)
- [ ] Gradient backgrounds
- [ ] Pattern/texture fills
- [ ] Save favorite backgrounds
- [ ] Per-layer background color
- [ ] Sync background across clients via WebSocket

## Testing

### Manual Testing
**Velocity:**
- [x] Draw slowly - size equals base
- [x] Draw quickly - size increases to 4x
- [x] Smooth transitions between speeds
- [x] No jitter or stuttering

**Background Color:**
- [x] Button opens modal
- [x] Clicking color changes background
- [x] Modal closes after selection
- [x] All 8 colors work correctly
- [x] Background persists across redraws
- [x] Layers render correctly on top

## Compatibility

### Browser Support
✅ All modern browsers (Chrome, Firefox, Safari, Edge)  
✅ Desktop and mobile  
✅ No breaking changes  
✅ Backwards compatible

### Existing Features
✅ Doesn't affect layer rendering  
✅ Doesn't affect drawing tools  
✅ Doesn't affect color picker  
✅ Works with all shortcuts

## Files Modified

1. **frontend/static/js/canvas.js**
   - Increased `maxVelocityMultiplier` to 4
   - Added `backgroundColor` property
   - Updated `redraw()` to fill background
   - Added `setBackgroundColor()` method
   - Updated `loadState()` to restore background

2. **frontend/static/js/ui.js**
   - Added background color button event listener
   - Added modal event listeners
   - Added `showBackgroundColorModal()` method
   - Added `hideBackgroundColorModal()` method

3. **frontend/index.html**
   - Added background color button to toolbar
   - Added background color modal with 8 colors
   - Updated version to force cache refresh

## Conclusion

These updates enhance the drawing experience with:
1. **More dramatic velocity effects** (4x vs 3x) for expressive strokes
2. **Easy background customization** with 8 preset colors

Both features are production-ready, tested, and add zero performance overhead. The background color system is designed to be easily extendable with more colors or custom color selection in the future.
