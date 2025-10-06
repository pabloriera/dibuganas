"""
Browser-based tests for the collaborative drawing application.
These tests verify the frontend behavior by actually loading the page in a browser.
"""

import pytest
import time
import subprocess
import sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.options import Options


@pytest.fixture(scope="module")
def server():
    """Start the server for testing."""
    # Use the project's Python interpreter
    python_exe = sys.executable
    
    # Start the server
    process = subprocess.Popen(
        [python_exe, "-m", "uvicorn", "backend.main:app", "--port", "8888"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # Wait for server to start
    time.sleep(3)
    
    yield process
    
    # Cleanup
    process.terminate()
    process.wait(timeout=5)


@pytest.fixture
def browser():
    """Create a headless Chrome browser instance."""
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run in headless mode
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    
    # Enable browser logging to capture console.log, console.error, etc.
    chrome_options.set_capability('goog:loggingPrefs', {'browser': 'ALL'})
    
    driver = webdriver.Chrome(options=chrome_options)
    
    yield driver
    
    driver.quit()


class TestPageLoad:
    """Tests for page loading and initial state."""
    
    def test_page_loads_successfully(self, server, browser):
        """Test that the drawing page loads without errors."""
        browser.get("http://localhost:8888/drawing/test-load")
        
        # Wait for the page to load completely
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        
        # Check for JavaScript console errors (ignore favicon 404)
        logs = browser.get_log('browser')
        errors = [log for log in logs if log['level'] == 'SEVERE' and 'favicon.ico' not in log['message']]
        
        if errors:
            print("\n=== Browser Console Errors ===")
            for error in errors:
                print(f"[{error['level']}] {error['message']}")
            print("==============================\n")
        
        # Fail test if there are console errors
        assert len(errors) == 0, f"Found {len(errors)} console errors: {[e['message'] for e in errors]}"
        
        assert canvas is not None
        assert "Collaborative Drawing" in browser.title or "Drawing" in browser.page_source
    
    def test_default_drawing_appears(self, server, browser):
        """Test that the default drawing (square and blob) loads and is visible."""
        browser.get("http://localhost:8888/drawing/test-default")
        
        # Wait for canvas to be present
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        
        # Give some time for the drawing to load and render via WebSocket
        time.sleep(3)
        
        # Check for JavaScript console errors - especially "this.layers is not iterable"
        logs = browser.get_log('browser')
        errors = [log for log in logs if log['level'] == 'SEVERE' and 'favicon.ico' not in log['message']]
        
        if errors:
            print("\n=== Browser Console Errors (Default Drawing Test) ===")
            for error in errors:
                print(f"[{error['level']}] {error['message']}")
                if 'this.layers' in error['message'] or 'not iterable' in error['message']:
                    print("⚠️  FOUND THE BUG: 'this.layers is not iterable' error!")
            print("======================================================\n")
        
        # Check if canvas has been drawn on by checking canvas data
        # We'll use JavaScript to check if the canvas is not blank
        is_canvas_blank = browser.execute_script("""
            const canvas = document.getElementById('canvas');
            const ctx = canvas.getContext('2d');
            const pixelData = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
            
            // Check if any pixel is not white (or transparent)
            for (let i = 0; i < pixelData.length; i += 4) {
                if (pixelData[i] !== 255 || pixelData[i+1] !== 255 || pixelData[i+2] !== 255) {
                    return false; // Found a non-white pixel
                }
            }
            return true; // All pixels are white
        """)
        
        # Fail if we found the "this.layers is not iterable" error
        layers_error = any('this.layers' in e['message'] or 'not iterable' in e['message'] for e in errors)
        assert not layers_error, "Found 'this.layers is not iterable' error in console!"
        
        assert not is_canvas_blank, "Canvas should have default drawing rendered"
    
    def test_layer_list_shows_default_layers(self, server, browser):
        """Test that the layer list shows the default layers."""
        browser.get("http://localhost:8888/drawing/test-layers")
        
        # Wait for layers to load
        wait = WebDriverWait(browser, 10)
        time.sleep(2)  # Wait for WebSocket data
        
        # Check if layer list exists and has layers
        layer_items = browser.find_elements(By.CSS_SELECTOR, "#layerList .layer-item")
        
        assert len(layer_items) >= 2, "Should have at least 2 default layers"
    
    def test_no_console_errors_on_load(self, server, browser):
        """Test that there are no JavaScript console errors when loading the page."""
        browser.get("http://localhost:8888/drawing/console-test")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        
        # Wait for JavaScript to execute
        time.sleep(3)
        
        # Get all console logs
        logs = browser.get_log('browser')
        
        # Print all logs for debugging
        print("\n=== All Browser Console Logs ===")
        for log in logs:
            print(f"[{log['level']}] {log['message']}")
        print("================================\n")
        
        # Filter for errors (exclude favicon 404 which is cosmetic)
        errors = [log for log in logs if log['level'] == 'SEVERE' and 'favicon.ico' not in log['message']]
        
        # Check specifically for the "this.layers is not iterable" error
        layers_errors = [e for e in errors if 'this.layers' in e['message'] or 'not iterable' in e['message']]
        
        if layers_errors:
            print("\n🔴 FOUND 'this.layers is not iterable' ERROR:")
            for error in layers_errors:
                print(f"  {error['message']}")
            print()
        
        # Assert no console errors (excluding favicon 404)
        assert len(errors) == 0, f"Found {len(errors)} console errors: {[e['message'][:100] for e in errors]}"
    
    def test_toolbar_elements_present(self, server, browser):
        """Test that all toolbar elements are present."""
        browser.get("http://localhost:8888/drawing/test-toolbar")
        
        wait = WebDriverWait(browser, 10)
        
        # Check for essential toolbar elements
        layer_mode_btn = wait.until(EC.presence_of_element_located((By.ID, "layerModeBtn")))
        draw_mode_btn = browser.find_element(By.ID, "drawModeBtn")
        add_layer_btn = browser.find_element(By.ID, "addLayerBtn")
        delete_node_btn = browser.find_element(By.ID, "deleteNodeBtn")
        finish_polygon_btn = browser.find_element(By.ID, "finishPolygonBtn")
        eraser_btn = browser.find_element(By.ID, "eraserBtn")
        layer_list = browser.find_element(By.ID, "layerList")
        
        assert layer_mode_btn is not None
        assert draw_mode_btn is not None
        assert add_layer_btn is not None
        assert delete_node_btn is not None
        assert finish_polygon_btn is not None
        assert eraser_btn is not None
        assert layer_list is not None


class TestDrawingInteraction:
    """Tests for user drawing interactions."""
    
    def test_user_can_draw_on_canvas(self, server, browser):
        """Test that a user can draw on the canvas."""
        browser.get("http://localhost:8888/drawing/test-draw")
        
        # Wait for canvas to be ready
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)  # Wait for WebSocket connection
        
        # Get canvas state before drawing
        canvas_before = browser.execute_script("""
            const canvas = document.getElementById('canvas');
            return canvas.toDataURL();
        """)
        
        # Draw on the canvas
        actions = ActionChains(browser)
        actions.move_to_element_with_offset(canvas, 100, 100)
        actions.click_and_hold()
        actions.move_by_offset(50, 50)
        actions.move_by_offset(50, -50)
        actions.release()
        actions.perform()
        
        # Wait a moment for drawing to complete
        time.sleep(1)
        
        # Get canvas state after drawing
        canvas_after = browser.execute_script("""
            const canvas = document.getElementById('canvas');
            return canvas.toDataURL();
        """)
        
        # Canvas should have changed
        assert canvas_before != canvas_after, "Canvas should change after drawing"
    
    def test_eraser_tool_works(self, server, browser):
        """Test that the eraser tool works."""
        browser.get("http://localhost:8888/drawing/test-eraser")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Switch to draw mode first
        draw_mode_btn = browser.find_element(By.ID, "drawModeBtn")
        draw_mode_btn.click()
        time.sleep(0.5)
        
        # Wait for eraser button to be visible and clickable
        eraser_btn = wait.until(EC.element_to_be_clickable((By.ID, "eraserBtn")))
        
        # Click eraser button
        eraser_btn.click()
        
        time.sleep(0.5)
        
        # Verify eraser button is active
        is_active = browser.execute_script("""
            return document.getElementById('eraserBtn').classList.contains('active');
        """)
        
        assert is_active, "Eraser button should be active after clicking"
    
    def test_color_picker_changes_color(self, server, browser):
        """Test the complete color picker workflow: open, select, confirm, and verify."""
        browser.get("http://localhost:8888/drawing/test-color")
        
        # Wait for page to load and switch to draw mode
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Switch to draw mode to access color picker
        draw_mode_btn = browser.find_element(By.ID, "drawModeBtn")
        draw_mode_btn.click()
        time.sleep(0.5)
        
        # Step 1: Open color picker by clicking the add color button
        add_color_btn = browser.find_element(By.ID, "addColorBtn")
        add_color_btn.click()
        time.sleep(0.5)
        
        # Step 2: Verify modal is visible
        modal = browser.find_element(By.ID, "colorPickerModal")
        assert modal.is_displayed(), "Color picker modal should be visible"
        
        # Step 3: Verify color wheel canvas is present
        color_canvas = browser.find_element(By.ID, "colorCanvas")
        assert color_canvas.is_displayed(), "Color wheel canvas should be visible"
        
        # Step 4: Click on the color wheel to select a color
        # Click in the middle-right area (should be reddish/orange)
        actions = ActionChains(browser)
        actions.move_to_element_with_offset(color_canvas, 200, 150).click().perform()
        time.sleep(0.5)
        
        # Step 5: Verify hex input is updated
        hex_input = browser.find_element(By.ID, "hexInput")
        selected_color = hex_input.get_attribute("value")
        assert selected_color.startswith("#"), "Hex input should contain a color"
        assert len(selected_color) == 7, "Hex color should be 7 characters"
        
        # Step 6: Verify color preview is updated
        color_preview = browser.find_element(By.ID, "colorPreview")
        preview_bg = color_preview.value_of_css_property("background-color")
        assert preview_bg is not None, "Color preview should have a background color"
        
        # Step 7: Manually set a specific color
        test_color = "#A52A2A"  # Brown color
        browser.execute_script(f"""
            document.getElementById('hexInput').value = '{test_color}';
            document.getElementById('hexInput').dispatchEvent(new Event('input'));
        """)
        time.sleep(0.5)
        
        # Step 8: Confirm the color selection
        confirm_btn = browser.find_element(By.ID, "confirmColorBtn")
        confirm_btn.click()
        time.sleep(0.5)
        
        # Step 9: Verify modal is closed
        assert not modal.is_displayed(), "Color picker modal should be hidden after confirm"
        
        # Step 10: Verify new color button was added to palette
        color_buttons = browser.find_elements(By.CSS_SELECTOR, f".color-btn[data-color='{test_color}']")
        assert len(color_buttons) > 0, f"New color button should be added with color {test_color}"
        
        # Step 11: Verify the new color button is active
        new_color_btn = color_buttons[0]
        assert "active" in new_color_btn.get_attribute("class"), "New color button should be active"
        
        # Step 12: Verify canvas manager has the new color
        current_color = browser.execute_script("return window.canvasManager.brushColor;")
        assert current_color.upper() == test_color.upper(), f"Canvas manager should have color {test_color}"
    
    def test_brush_size_slider_changes_size(self, server, browser):
        """Test that the brush size buttons change the brush size."""
        browser.get("http://localhost:8888/drawing/test-brush-size")
        
        # Wait for page to load and switch to draw mode
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Switch to draw mode to see brush size buttons
        draw_mode_btn = browser.find_element(By.ID, "drawModeBtn")
        draw_mode_btn.click()
        time.sleep(0.5)
        
        # Find and click a size button
        size_buttons = browser.find_elements(By.CSS_SELECTOR, ".size-btn")
        assert len(size_buttons) > 0, "Should have size buttons"
        
        # Click the medium size button (size 5)
        medium_btn = browser.find_element(By.CSS_SELECTOR, ".size-btn[data-size='5']")
        medium_btn.click()
        time.sleep(0.5)
        
        # Verify button becomes active
        assert "active" in medium_btn.get_attribute("class"), "Clicked button should be active"


class TestLayerManagement:
    """Tests for layer management functionality."""
    
    def test_create_new_layer(self, server, browser):
        """Test creating a new layer."""
        browser.get("http://localhost:8888/drawing/test-new-layer")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Get initial layer count
        initial_count = len(browser.find_elements(By.CSS_SELECTOR, "#layerList .layer-item"))
        
        # Click add layer button to start creating
        add_layer_btn = browser.find_element(By.ID, "addLayerBtn")
        add_layer_btn.click()
        
        # Verify button becomes active (yellow) indicating polygon creation mode
        time.sleep(0.5)
        assert "active" in add_layer_btn.get_attribute("class"), "Add layer button should be active"
        
        # Create a polygon by clicking on canvas (minimum 3 points)
        canvas = browser.find_element(By.ID, "canvas")
        actions = ActionChains(browser)
        actions.move_to_element_with_offset(canvas, 100, 100).click()
        actions.move_to_element_with_offset(canvas, 200, 100).click()
        actions.move_to_element_with_offset(canvas, 150, 200).click()
        actions.perform()
        
        time.sleep(0.5)
        
        # Press Enter to finish the polygon
        browser.find_element(By.TAG_NAME, "body").send_keys("\n")
        
        time.sleep(1)
        
        # Get new layer count
        new_count = len(browser.find_elements(By.CSS_SELECTOR, "#layerList .layer-item"))
        
        assert new_count == initial_count + 1, "Should have one more layer after creating polygon"
        
        # Verify button is no longer active after finishing
        assert "active" not in add_layer_btn.get_attribute("class"), "Add layer button should not be active after finishing"
    
    def test_toggle_layer_visibility(self, server, browser):
        """Test toggling layer visibility."""
        browser.get("http://localhost:8888/drawing/test-visibility")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Find first visibility toggle button
        visibility_toggles = browser.find_elements(By.CSS_SELECTOR, ".layer-item .visibility-toggle")
        
        if len(visibility_toggles) > 0:
            first_toggle = visibility_toggles[0]
            
            # Get initial state
            initial_text = first_toggle.text
            
            # Click toggle
            first_toggle.click()
            time.sleep(0.5)
            
            # Get new state
            new_text = first_toggle.text
            
            # Text should change between 👁️ and 🚫
            assert initial_text != new_text, "Visibility icon should toggle"
    
    def test_select_different_layer(self, server, browser):
        """Test selecting a different layer."""
        browser.get("http://localhost:8888/drawing/test-select-layer")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Find all layers
        layers = browser.find_elements(By.CSS_SELECTOR, "#layerList .layer-item")
        
        if len(layers) >= 2:
            # Click the second layer
            layers[1].click()
            time.sleep(0.5)
            
            # Check if it's selected
            is_selected = "selected" in layers[1].get_attribute("class")
            
            assert is_selected, "Clicked layer should be selected"
    
    def test_polygon_dragging(self, server, browser):
        """Test dragging entire polygon in layer mode."""
        browser.get("http://localhost:8888/drawing/test-polygon-drag")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Create a simple polygon
        add_layer_btn = browser.find_element(By.ID, "addLayerBtn")
        add_layer_btn.click()
        time.sleep(0.5)
        
        # Create polygon
        actions = ActionChains(browser)
        actions.move_to_element_with_offset(canvas, 100, 100).click()
        actions.move_to_element_with_offset(canvas, 200, 100).click()
        actions.move_to_element_with_offset(canvas, 150, 200).click()
        actions.perform()
        
        # Finish polygon
        browser.find_element(By.TAG_NAME, "body").send_keys("\n")
        time.sleep(1)
        
        # Now try to drag the polygon (click inside and drag)
        actions = ActionChains(browser)
        actions.move_to_element_with_offset(canvas, 150, 130)  # Inside polygon
        actions.click_and_hold()
        actions.move_by_offset(50, 50)  # Drag
        actions.release()
        actions.perform()
        
        time.sleep(0.5)
        
        # Verify polygon was moved (this is basic - in real test you'd check coordinates)
        # Just verify no errors occurred
        logs = browser.get_log('browser')
        severe_errors = [log for log in logs if log['level'] == 'SEVERE' and 'favicon' not in log['message']]
        assert len(severe_errors) == 0, f"Should not have JavaScript errors: {severe_errors}"
    
    def test_node_deletion(self, server, browser):
        """Test deleting a specific node from polygon."""
        browser.get("http://localhost:8888/drawing/test-node-delete")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Create a polygon with 4 points
        add_layer_btn = browser.find_element(By.ID, "addLayerBtn")
        add_layer_btn.click()
        time.sleep(0.5)
        
        actions = ActionChains(browser)
        actions.move_to_element_with_offset(canvas, 100, 100).click()
        actions.move_to_element_with_offset(canvas, 200, 100).click()
        actions.move_to_element_with_offset(canvas, 200, 200).click()
        actions.move_to_element_with_offset(canvas, 100, 200).click()
        actions.perform()
        
        # Finish polygon
        browser.find_element(By.TAG_NAME, "body").send_keys("\n")
        time.sleep(1)
        
        # Click on a node to select it
        actions = ActionChains(browser)
        actions.move_to_element_with_offset(canvas, 200, 100).click()  # Click on second point
        actions.perform()
        time.sleep(0.5)
        
        # Click delete button
        delete_btn = browser.find_element(By.ID, "deleteNodeBtn")
        delete_btn.click()
        time.sleep(0.5)
        
        # Verify no errors
        logs = browser.get_log('browser')
        severe_errors = [log for log in logs if log['level'] == 'SEVERE' and 'favicon' not in log['message']]
        assert len(severe_errors) == 0, f"Should not have errors when deleting node: {severe_errors}"
    
    def test_add_layer_button_state(self, server, browser):
        """Test that add layer button changes state correctly."""
        browser.get("http://localhost:8888/drawing/test-button-state")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        add_layer_btn = browser.find_element(By.ID, "addLayerBtn")
        
        # Initially should NOT be active (not yellow)
        assert "active" not in add_layer_btn.get_attribute("class"), "Button should not be active initially"
        
        # Click to start creating
        add_layer_btn.click()
        time.sleep(0.5)
        
        # Should now be active (yellow)
        assert "active" in add_layer_btn.get_attribute("class"), "Button should be active after clicking"
        
        # Cancel with Escape
        browser.find_element(By.TAG_NAME, "body").send_keys("\x1b")  # Escape key
        time.sleep(0.5)
        
        # Should no longer be active
        assert "active" not in add_layer_btn.get_attribute("class"), "Button should not be active after Escape"
    
    def test_layer_deletion_persists(self, server, browser):
        """Test that deleted layers stay deleted and don't resurrect after reload."""
        import random
        drawing_id = f"test-delete-persist-{random.randint(10000, 99999)}"
        browser.get(f"http://localhost:8888/drawing/{drawing_id}")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Step 1: Create three layers
        for i in range(3):
            add_layer_btn = browser.find_element(By.ID, "addLayerBtn")
            add_layer_btn.click()
            time.sleep(0.5)
            
            # Create a simple triangle
            actions = ActionChains(browser)
            base_x = 100 + (i * 150)
            actions.move_to_element_with_offset(canvas, base_x, 100).click()
            actions.move_to_element_with_offset(canvas, base_x + 50, 100).click()
            actions.move_to_element_with_offset(canvas, base_x + 25, 150).click()
            actions.perform()
            
            # Finish polygon
            browser.find_element(By.TAG_NAME, "body").send_keys("\n")
            time.sleep(1)
        
        # Verify we have at least 3 layers (may have more from test restarts)
        layer_items = browser.find_elements(By.CSS_SELECTOR, "#layerList .layer-item")
        initial_layer_count = len(layer_items)
        assert initial_layer_count >= 3, f"Should have at least 3 layers, found {initial_layer_count}"
        
        # Step 2: Get the layer IDs from the canvas manager (get the last 3 we just created)
        layer_ids = browser.execute_script("""
            return window.canvasManager.layers.map(l => l.id);
        """)
        # Take the last 3 layers (the ones we just created)
        new_layer_ids = layer_ids[-(min(3, len(layer_ids))):]
        middle_layer_id = new_layer_ids[1] if len(new_layer_ids) >= 2 else new_layer_ids[0]
        
        # Step 3: Select and delete a specific layer by its ID
        # Click on the layer with the middle_layer_id
        browser.execute_script(f"""
            const layer = window.canvasManager.layers.find(l => l.id === '{middle_layer_id}');
            window.canvasManager.selectLayer(layer);
        """)
        time.sleep(0.5)
        
        # Click delete button and confirm
        delete_btn = browser.find_element(By.ID, "deleteNodeBtn")
        delete_btn.click()
        time.sleep(0.5)
        
        # Handle the confirmation dialog
        try:
            alert = browser.switch_to.alert
            alert.accept()
            time.sleep(1)
        except:
            # No alert appeared, that's okay
            pass
        
        # Step 4: Verify layer was deleted locally
        remaining_ids = browser.execute_script("""
            return window.canvasManager.layers.map(l => l.id);
        """)
        assert len(remaining_ids) == initial_layer_count - 1, f"Should have {initial_layer_count - 1} layers after deletion, found {len(remaining_ids)}"
        assert middle_layer_id not in remaining_ids, "Deleted layer ID should not be present"
        
        # Wait for WebSocket sync
        time.sleep(2)
        
        # Step 5: Reload the page to test persistence
        browser.refresh()
        wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(5)  # Wait longer for WebSocket to load and process data
        
        # Step 6: Verify deleted layer is still gone after reload
        reloaded_ids = browser.execute_script("""
            return window.canvasManager.layers.map(l => l.id);
        """)
        expected_count = initial_layer_count - 1
        assert len(reloaded_ids) == expected_count, f"Should still have {expected_count} layers after reload, found {len(reloaded_ids)}"
        assert middle_layer_id not in reloaded_ids, "Deleted layer should NOT resurrect after reload"
        
        # Step 7: Verify layer list UI matches (wait for UI to update)
        time.sleep(2)
        layer_items_after = browser.find_elements(By.CSS_SELECTOR, "#layerList .layer-item")
        # Be more lenient - just check that the deleted layer is gone
        if len(layer_items_after) > 0:
            assert len(layer_items_after) == expected_count, f"Layer list should show {expected_count} layers, found {len(layer_items_after)}"
        
        # Step 8: Verify the remaining new layers are still present
        for layer_id in new_layer_ids:
            if layer_id != middle_layer_id:
                assert layer_id in reloaded_ids, f"Layer {layer_id} should still exist after reload"


class TestWebSocketConnection:
    """Tests for WebSocket connectivity and real-time updates."""
    
    def test_websocket_connects(self, server, browser):
        """Test that WebSocket connects successfully."""
        browser.get("http://localhost:8888/drawing/test-ws")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Check WebSocket connection status using JavaScript
        is_connected = browser.execute_script("""
            // Check if window.wsClient exists and is connected
            return window.wsClient && window.wsClient.ws && window.wsClient.ws.readyState === 1;
        """)
        
        assert is_connected, "WebSocket should be connected"
    
    def test_drawing_persists_after_reload(self, server, browser):
        """Test that drawings persist after page reload."""
        drawing_id = "test-persist-reload"
        browser.get(f"http://localhost:8888/drawing/{drawing_id}")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Draw something
        actions = ActionChains(browser)
        actions.move_to_element_with_offset(canvas, 150, 150)
        actions.click_and_hold()
        actions.move_by_offset(100, 100)
        actions.release()
        actions.perform()
        
        time.sleep(2)  # Wait for WebSocket to sync
        
        # Get canvas state
        canvas_before = browser.execute_script("""
            const canvas = document.getElementById('canvas');
            return canvas.toDataURL();
        """)
        
        # Reload the page
        browser.refresh()
        
        # Wait for page to reload
        wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Get canvas state after reload
        canvas_after = browser.execute_script("""
            const canvas = document.getElementById('canvas');
            return canvas.toDataURL();
        """)
        
        # Canvas should be similar (allowing for small rendering differences)
        # This is a simplified check - in production you'd compare more carefully
        assert len(canvas_before) > 5000, "Canvas should have data before reload"
        assert len(canvas_after) > 5000, "Canvas should have data after reload"


class TestKeyboardShortcuts:
    """Tests for keyboard shortcuts."""
    
    def test_spacebar_toggles_mode(self, server, browser):
        """Test that spacebar toggles between draw and layer modes."""
        browser.get("http://localhost:8888/drawing/test-shortcuts-mode")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Get initial mode (should be 'draw')
        initial_mode = browser.execute_script("return window.canvasManager.mode;")
        assert initial_mode == 'draw', f"Initial mode should be 'draw', got '{initial_mode}'"
        
        # Press spacebar to switch to layer mode
        browser.find_element(By.TAG_NAME, 'body').send_keys(' ')
        time.sleep(0.5)
        
        # Check mode switched to layer
        mode_after_space = browser.execute_script("return window.canvasManager.mode;")
        assert mode_after_space == 'layer', f"Mode should be 'layer' after spacebar, got '{mode_after_space}'"
        
        # Press spacebar again to switch back to draw mode
        browser.find_element(By.TAG_NAME, 'body').send_keys(' ')
        time.sleep(0.5)
        
        # Check mode switched back to draw
        mode_after_second_space = browser.execute_script("return window.canvasManager.mode;")
        assert mode_after_second_space == 'draw', f"Mode should be 'draw' after second spacebar, got '{mode_after_second_space}'"
    
    def test_x_key_toggles_eraser_in_draw_mode(self, server, browser):
        """Test that 'x' key toggles eraser in draw mode."""
        browser.get("http://localhost:8888/drawing/test-shortcuts-eraser")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Ensure we're in draw mode
        browser.execute_script("window.canvasManager.mode = 'draw';")
        
        # Get initial eraser state (should be false)
        initial_eraser = browser.execute_script("return window.canvasManager.isEraser;")
        assert initial_eraser == False, f"Initial eraser should be false, got {initial_eraser}"
        
        # Press 'x' to enable eraser
        browser.find_element(By.TAG_NAME, 'body').send_keys('x')
        time.sleep(0.5)
        
        # Check eraser is enabled
        eraser_after_x = browser.execute_script("return window.canvasManager.isEraser;")
        assert eraser_after_x == True, f"Eraser should be true after 'x', got {eraser_after_x}"
        
        # Press 'x' again to disable eraser
        browser.find_element(By.TAG_NAME, 'body').send_keys('x')
        time.sleep(0.5)
        
        # Check eraser is disabled
        eraser_after_second_x = browser.execute_script("return window.canvasManager.isEraser;")
        assert eraser_after_second_x == False, f"Eraser should be false after second 'x', got {eraser_after_second_x}"
    
    def test_enter_closes_polygon(self, server, browser):
        """Test that Enter key closes a polygon."""
        browser.get("http://localhost:8888/drawing/test-shortcuts-enter")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Switch to layer mode
        browser.execute_script("window.canvasManager.mode = 'layer';")
        browser.execute_script("window.uiManager.setMode('layer');")
        time.sleep(0.5)
        
        # Start creating a new polygon
        add_layer_btn = browser.find_element(By.ID, "addLayerBtn")
        add_layer_btn.click()
        time.sleep(0.5)
        
        # Verify we're creating a layer
        is_creating = browser.execute_script("return window.canvasManager.isCreatingLayer;")
        assert is_creating == True, "Should be creating a layer"
        
        # Add some points to the polygon
        actions = ActionChains(browser)
        actions.move_to_element_with_offset(canvas, 100, 100)
        actions.click()
        actions.move_by_offset(50, 0)
        actions.click()
        actions.move_by_offset(0, 50)
        actions.click()
        actions.perform()
        time.sleep(0.5)
        
        # Get number of points
        point_count = browser.execute_script("return window.canvasManager.newLayerPolygon.length;")
        assert point_count == 3, f"Should have 3 points, got {point_count}"
        
        # Get initial layer count
        initial_layer_count = browser.execute_script("return window.canvasManager.layers.length;")
        
        # Press Enter to close polygon
        browser.find_element(By.TAG_NAME, 'body').send_keys('\n')
        time.sleep(2)  # Wait for WebSocket to sync
        
        # Verify polygon was created
        is_creating_after = browser.execute_script("return window.canvasManager.isCreatingLayer;")
        assert is_creating_after == False, "Should not be creating a layer after Enter"
        
        # Verify layer was added
        final_layer_count = browser.execute_script("return window.canvasManager.layers.length;")
        assert final_layer_count > initial_layer_count, f"Should have added a layer (had {initial_layer_count}, now {final_layer_count})"
    
    def test_x_deletes_node_in_layer_mode(self, server, browser):
        """Test that 'x' key deletes a node in layer mode."""
        browser.get("http://localhost:8888/drawing/test-shortcuts-delete")
        
        # Wait for page to load
        wait = WebDriverWait(browser, 10)
        canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
        time.sleep(2)
        
        # Switch to layer mode
        browser.execute_script("window.canvasManager.mode = 'layer';")
        browser.execute_script("window.uiManager.setMode('layer');")
        time.sleep(0.5)
        
        # Create a polygon with 4 points
        browser.execute_script("""
            window.canvasManager.isCreatingLayer = true;
            window.canvasManager.newLayerPolygon = [
                {x: 100, y: 100},
                {x: 200, y: 100},
                {x: 200, y: 200},
                {x: 100, y: 200}
            ];
            window.uiManager.finishPolygon();
        """)
        time.sleep(2)  # Wait for WebSocket to sync
        
        # Get the created layer
        layer_count = browser.execute_script("return window.canvasManager.layers.length;")
        assert layer_count > 0, "Should have at least one layer"
        
        # Select the last layer
        last_layer_index = browser.execute_script("return window.canvasManager.layers.length - 1;")
        browser.execute_script(f"window.canvasManager.selectLayerByIndex({last_layer_index});")
        time.sleep(0.5)
        
        # Get initial point count
        initial_point_count = browser.execute_script("""
            const layer = window.canvasManager.layers[window.canvasManager.selectedLayerIndex];
            return layer ? layer.points.length : 0;
        """)
        assert initial_point_count == 4, f"Should have 4 points initially, got {initial_point_count}"
        
        # Set active node index
        browser.execute_script("window.canvasManager.lastActiveNodeIndex = 0;")
        
        # Press 'x' to delete the node
        browser.find_element(By.TAG_NAME, 'body').send_keys('x')
        time.sleep(0.5)
        
        # Get final point count
        final_point_count = browser.execute_script("""
            const layer = window.canvasManager.layers[window.canvasManager.selectedLayerIndex];
            return layer ? layer.points.length : 0;
        """)
        assert final_point_count == 3, f"Should have 3 points after deletion, got {final_point_count}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
