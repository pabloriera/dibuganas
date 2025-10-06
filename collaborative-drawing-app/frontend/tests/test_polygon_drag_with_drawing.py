"""
Test to verify that drawing data moves with polygon when dragging.
"""

import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.options import Options
import subprocess
import sys


@pytest.fixture(scope="module")
def server():
    """Start the server for testing."""
    python_exe = sys.executable
    process = subprocess.Popen(
        [python_exe, "-m", "uvicorn", "backend.main:app", "--port", "8889"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(3)
    yield process
    process.terminate()
    process.wait(timeout=5)


@pytest.fixture
def browser():
    """Create a headless Chrome browser instance."""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.set_capability('goog:loggingPrefs', {'browser': 'ALL'})
    
    driver = webdriver.Chrome(options=chrome_options)
    yield driver
    driver.quit()


def test_polygon_drag_moves_drawing(server, browser):
    """Test that drawing data moves with polygon when dragging."""
    browser.get("http://localhost:8889/drawing/test-polygon-drag-with-drawing")
    
    wait = WebDriverWait(browser, 10)
    canvas = wait.until(EC.presence_of_element_located((By.ID, "canvas")))
    time.sleep(2)
    
    # Step 1: Create a polygon
    add_layer_btn = browser.find_element(By.ID, "addLayerBtn")
    add_layer_btn.click()
    time.sleep(0.5)
    
    # Create a simple square polygon
    actions = ActionChains(browser)
    actions.move_to_element_with_offset(canvas, 100, 100).click()
    actions.move_to_element_with_offset(canvas, 300, 100).click()
    actions.move_to_element_with_offset(canvas, 300, 300).click()
    actions.move_to_element_with_offset(canvas, 100, 300).click()
    actions.perform()
    
    # Finish polygon
    browser.find_element(By.TAG_NAME, "body").send_keys("\n")
    time.sleep(1)
    
    # Step 2: Switch to draw mode
    draw_mode_btn = browser.find_element(By.ID, "drawModeBtn")
    draw_mode_btn.click()
    time.sleep(0.5)
    
    # Step 3: Draw something inside the polygon
    actions = ActionChains(browser)
    actions.move_to_element_with_offset(canvas, 150, 150)
    actions.click_and_hold()
    actions.move_by_offset(100, 100)
    actions.release()
    actions.perform()
    time.sleep(1)
    
    # Get canvas state with drawing
    canvas_with_drawing = browser.execute_script("""
        const canvas = document.getElementById('canvas');
        return canvas.toDataURL();
    """)
    
    # Step 4: Switch back to layer mode
    layer_mode_btn = browser.find_element(By.ID, "layerModeBtn")
    layer_mode_btn.click()
    time.sleep(0.5)
    
    # Step 5: Get drawing data point before dragging
    drawing_data_before = browser.execute_script("""
        if (window.canvasManager.selectedLayer && window.canvasManager.selectedLayer.drawingData) {
            const firstAction = window.canvasManager.selectedLayer.drawingData[0];
            if (firstAction && firstAction.from) {
                return {x: firstAction.from.x, y: firstAction.from.y};
            }
        }
        return null;
    """)
    
    print(f"Drawing point before drag: {drawing_data_before}")
    assert drawing_data_before is not None, "Should have drawing data"
    
    # Step 6: Drag the polygon
    actions = ActionChains(browser)
    actions.move_to_element_with_offset(canvas, 200, 200)  # Inside polygon
    actions.click_and_hold()
    actions.move_by_offset(100, 50)  # Drag by dx=100, dy=50
    actions.release()
    actions.perform()
    time.sleep(1)
    
    # Step 7: Get drawing data point after dragging
    drawing_data_after = browser.execute_script("""
        if (window.canvasManager.selectedLayer && window.canvasManager.selectedLayer.drawingData) {
            const firstAction = window.canvasManager.selectedLayer.drawingData[0];
            if (firstAction && firstAction.from) {
                return {x: firstAction.from.x, y: firstAction.from.y};
            }
        }
        return null;
    """)
    
    print(f"Drawing point after drag: {drawing_data_after}")
    assert drawing_data_after is not None, "Should still have drawing data after drag"
    
    # Step 8: Verify the drawing moved approximately by the drag amount
    dx_expected = 100
    dy_expected = 50
    tolerance = 10  # Allow some tolerance for rounding
    
    dx_actual = drawing_data_after['x'] - drawing_data_before['x']
    dy_actual = drawing_data_after['y'] - drawing_data_before['y']
    
    print(f"Expected offset: dx={dx_expected}, dy={dy_expected}")
    print(f"Actual offset: dx={dx_actual}, dy={dy_actual}")
    
    assert abs(dx_actual - dx_expected) < tolerance, f"Drawing should move by ~{dx_expected}px in X, moved by {dx_actual}px"
    assert abs(dy_actual - dy_expected) < tolerance, f"Drawing should move by ~{dy_expected}px in Y, moved by {dy_actual}px"
    
    # Step 9: Get canvas state after dragging
    canvas_after_drag = browser.execute_script("""
        const canvas = document.getElementById('canvas');
        return canvas.toDataURL();
    """)
    
    # Canvas should be different (drawing moved)
    assert canvas_with_drawing != canvas_after_drag, "Canvas should change after dragging polygon with drawing"
    
    # Check for errors
    logs = browser.get_log('browser')
    severe_errors = [log for log in logs if log['level'] == 'SEVERE' and 'favicon' not in log['message']]
    assert len(severe_errors) == 0, f"Should not have JavaScript errors: {severe_errors}"
    
    print("✅ Test passed! Drawing moves with polygon when dragging.")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
