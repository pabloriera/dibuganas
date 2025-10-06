# Frontend Browser Testing

This directory contains browser-based automated tests for the collaborative drawing application. These tests verify the actual frontend behavior by loading the application in a real browser.

## What Gets Tested

### 1. Page Load Tests (`TestPageLoad`)
- **Page loads successfully**: Verifies the drawing page loads without errors
- **Default drawing appears**: Confirms the square and blob default drawing renders
- **Layer list shows default layers**: Checks that layers are listed in the UI
- **Toolbar elements present**: Verifies all toolbar controls exist

### 2. Drawing Interaction Tests (`TestDrawingInteraction`)
- **User can draw on canvas**: Simulates mouse movements to draw
- **Eraser tool works**: Tests the eraser button and functionality
- **Color picker changes color**: Verifies color selection
- **Brush size slider changes size**: Tests brush size control

### 3. Layer Management Tests (`TestLayerManagement`)
- **Create new layer**: Tests the "New Layer" button
- **Toggle layer visibility**: Tests showing/hiding layers
- **Select different layer**: Tests switching between layers

### 4. WebSocket Connection Tests (`TestWebSocketConnection`)
- **WebSocket connects**: Verifies real-time connection establishes
- **Drawing persists after reload**: Tests data persistence

## Requirements

Install the testing dependencies:

```bash
pip install -r frontend/tests/requirements.txt
```

This installs:
- **selenium**: Browser automation framework
- **pytest**: Test runner
- **pytest-timeout**: Prevents tests from hanging
- **webdriver-manager**: Automatically manages Chrome/Firefox drivers

## Running the Tests

### Run all browser tests:

```bash
pytest frontend/tests/test_browser.py -v
```

### Run a specific test class:

```bash
pytest frontend/tests/test_browser.py::TestPageLoad -v
```

### Run a specific test:

```bash
pytest frontend/tests/test_browser.py::TestPageLoad::test_page_loads_successfully -v
```

### Run with detailed output:

```bash
pytest frontend/tests/test_browser.py -v -s
```

## How It Works

### Server Fixture
The tests automatically start a uvicorn server on port 8888 before running tests, and shut it down afterward:

```python
@pytest.fixture(scope="module")
def server():
    """Start the server for testing."""
    process = subprocess.Popen([...])
    yield process
    process.terminate()
```

### Browser Fixture
Each test gets a fresh Chrome browser instance in headless mode:

```python
@pytest.fixture
def browser():
    """Create a headless Chrome browser instance."""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    driver = webdriver.Chrome(options=chrome_options)
    yield driver
    driver.quit()
```

### Test Structure
Tests follow this pattern:

1. **Load the page**: `browser.get("http://localhost:8888/drawing/test-id")`
2. **Wait for elements**: Use `WebDriverWait` to ensure page is ready
3. **Interact**: Click buttons, draw on canvas, change settings
4. **Verify**: Assert that expected changes occurred

## Example: Testing User Drawing

```python
def test_user_can_draw_on_canvas(self, server, browser):
    browser.get("http://localhost:8888/drawing/test-draw")
    
    # Wait for canvas
    canvas = WebDriverWait(browser, 10).until(
        EC.presence_of_element_located((By.ID, "canvas"))
    )
    
    # Get canvas state before drawing
    canvas_before = browser.execute_script("""
        return document.getElementById('canvas').toDataURL();
    """)
    
    # Draw on canvas
    actions = ActionChains(browser)
    actions.move_to_element_with_offset(canvas, 100, 100)
    actions.click_and_hold()
    actions.move_by_offset(50, 50)
    actions.release()
    actions.perform()
    
    # Verify canvas changed
    canvas_after = browser.execute_script("""
        return document.getElementById('canvas').toDataURL();
    """)
    
    assert canvas_before != canvas_after
```

## Troubleshooting

### Chrome Driver Issues

If you get errors about Chrome driver:

1. **Install Chrome browser** (if not already installed)
2. **Let webdriver-manager handle it** - it should auto-download the driver
3. **Manual installation**: Download from https://chromedriver.chromium.org/

### Headless Mode Issues

If tests fail in headless mode but work with a visible browser, remove the headless option:

```python
# Comment out this line:
# chrome_options.add_argument("--headless")
```

### Timeout Issues

If tests timeout waiting for elements:

1. Increase wait time in `WebDriverWait(browser, 10)` → `WebDriverWait(browser, 20)`
2. Add more sleep time after page loads
3. Check that the server is actually running and accessible

### WebSocket Connection Issues

If WebSocket tests fail:

1. Ensure port 8888 is available
2. Check that WebSocket endpoint is working: open browser to `ws://localhost:8888/ws/test`
3. Verify the `window.wsClient` object is created in `main.js`

## Integration with CI/CD

To run these tests in a CI environment (GitHub Actions, GitLab CI, etc.):

```yaml
# Example GitHub Actions workflow
- name: Install Chrome
  run: |
    wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
    sudo sh -c 'echo "deb http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list'
    sudo apt-get update
    sudo apt-get install google-chrome-stable

- name: Install test dependencies
  run: pip install -r frontend/tests/requirements.txt

- name: Run browser tests
  run: pytest frontend/tests/test_browser.py -v
```

## What's Not Tested

These browser tests complement but don't replace:

1. **Backend unit tests** (`backend/tests/test_*.py`): Test Python logic
2. **Integration tests** (`backend/tests/test_integration.py`): Test HTTP/WebSocket APIs
3. **Manual testing**: Always test real user workflows manually

## Future Improvements

Potential additions to the test suite:

1. **Multi-browser support**: Test on Firefox, Safari, Edge
2. **Mobile viewport testing**: Test responsive design
3. **Performance testing**: Measure render times, memory usage
4. **Accessibility testing**: Check ARIA labels, keyboard navigation
5. **Visual regression testing**: Screenshot comparison
6. **Multi-user scenarios**: Open multiple browser instances
