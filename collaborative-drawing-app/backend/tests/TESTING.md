# Testing Guide

This document describes how to run and write tests for the Collaborative Drawing Application.

## Backend Tests

### Prerequisites

Install test dependencies:

```bash
cd collaborative-drawing-app
source venv/bin/activate  # or .\venv\Scripts\activate on Windows
pip install -r backend/requirements.txt
```

### Running Backend Tests

Run all tests:

```bash
# From the project root directory
pytest backend/tests/ -v
```

Run specific test file:

```bash
pytest backend/tests/test_drawings_db.py -v
pytest backend/tests/test_persistence.py -v
pytest backend/tests/test_main.py -v
```

Run tests with coverage:

```bash
pytest backend/tests/ --cov=backend --cov-report=html
```

### Backend Test Structure

```
backend/tests/
├── __init__.py
├── conftest.py              # Pytest configuration and fixtures
├── test_drawings_db.py      # Tests for in-memory database
├── test_persistence.py      # Tests for file persistence
└── test_main.py            # Tests for FastAPI endpoints and WebSockets
```

### What's Tested - Backend

#### test_drawings_db.py
- ✅ Creating new drawings
- ✅ Getting existing drawings
- ✅ Updating drawings
- ✅ Checking drawing existence
- ✅ Getting all drawings
- ✅ Data integrity and edge cases
- ✅ Special characters in IDs
- ✅ Layer data persistence

#### test_persistence.py
- ✅ Data directory creation
- ✅ File path generation and sanitization
- ✅ Saving drawings to disk
- ✅ Loading drawings from disk
- ✅ Saving multiple drawings
- ✅ Loading all drawings
- ✅ Handling invalid JSON files
- ✅ Save/load roundtrip integrity
- ✅ Timestamp updates

#### test_main.py
- ✅ Root endpoint
- ✅ Drawing page endpoint
- ✅ Drawing data API endpoint
- ✅ Static file serving
- ✅ WebSocket connection
- ✅ WebSocket layer creation
- ✅ WebSocket layer updates
- ✅ WebSocket draw actions
- ✅ WebSocket layer deletion
- ✅ Multiple clients same drawing
- ✅ Drawing isolation
- ✅ Startup/shutdown events

## Frontend Tests

### Running Frontend Tests

#### Option 1: Browser Test Runner

1. Start the development server:
   ```bash
   uvicorn backend.main:app --host 0.0.0.0 --port 8000
   ```

2. Open in your browser:
   ```
   http://localhost:8000/static/../tests/test_runner.html
   ```
   
   Or open `frontend/tests/test_runner.html` directly

3. Click "Run All Tests"

#### Option 2: Manual Testing

See the [Frontend Testing README](../frontend/tests/README.md) for detailed manual testing procedures.

### What's Tested - Frontend

#### CanvasManager Tests
- ✅ Initialization
- ✅ Starting new layers
- ✅ Adding polygon points
- ✅ Finishing polygons
- ✅ Point-in-polygon detection
- ✅ Layer selection by index
- ✅ Layer visibility toggling
- ✅ State loading
- ✅ Brush settings
- ✅ Eraser mode

#### WebSocketClient Tests
- ✅ Class structure
- ✅ Method availability

#### Integration Tests
- ✅ Complete layer creation and drawing workflow
- ✅ Multiple layer management
- ✅ Mode switching

## Test Coverage Summary

### Backend Coverage
- **drawings_db.py**: ~100% coverage
- **persistence.py**: ~95% coverage (some error handling branches)
- **main.py**: ~85% coverage (WebSocket edge cases, background tasks)

### Frontend Coverage
- **canvas.js**: ~60% coverage (core functionality)
- **websocket.js**: ~40% coverage (requires live server)
- **ui.js**: Manual testing required for UI interactions

## Writing New Tests

### Backend Test Example

```python
def test_new_feature(clean_db):
    """Test description."""
    # Arrange
    drawing = get_drawing("test-id")
    
    # Act
    result = some_function(drawing)
    
    # Assert
    assert result is not None
    assert result["id"] == "test-id"
```

### Frontend Test Example

```javascript
runner.test('Feature description', () => {
    const manager = new CanvasManager('test-canvas');
    
    // Perform action
    manager.someMethod();
    
    // Assert
    runner.assertEqual(manager.someProperty, expectedValue);
});
```

## Continuous Integration

For CI/CD pipelines, use:

```bash
# Run all backend tests with coverage
pytest backend/tests/ --cov=backend --cov-report=xml --cov-report=term

# Check for test failures
if [ $? -ne 0 ]; then
    echo "Tests failed"
    exit 1
fi
```

## Known Test Limitations

1. **WebSocket Full Integration**: Real-time multi-client tests require manual testing
2. **Browser Compatibility**: Frontend tests should be run in multiple browsers
3. **Touch Events**: Mobile touch interactions require device testing
4. **Performance Tests**: Load testing not included
5. **Security Tests**: Penetration testing not included

## Test Data

Tests use:
- Temporary directories for file persistence tests
- In-memory database cleared between tests
- Mock WebSocket connections for unit tests

## Troubleshooting

### Tests fail with import errors
```bash
# Make sure you're in the project root
cd collaborative-drawing-app

# Reinstall dependencies
pip install -r backend/requirements.txt
```

### WebSocket tests fail
```bash
# Check if FastAPI and httpx are installed
pip list | grep -E "fastapi|httpx"

# Reinstall if needed
pip install --force-reinstall fastapi httpx
```

### Frontend tests don't run
- Ensure JavaScript files are loaded correctly
- Check browser console for errors
- Verify canvas element exists in the DOM

## Best Practices

1. **Write tests first** (TDD) when adding new features
2. **Keep tests isolated** - use fixtures and cleanup
3. **Test edge cases** - empty inputs, invalid data, etc.
4. **Mock external dependencies** - WebSockets, file I/O, etc.
5. **Use descriptive test names** - clearly state what is being tested
6. **Keep tests fast** - avoid unnecessary delays
7. **Clean up after tests** - remove temp files, clear database

## Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [Testing WebSockets](https://fastapi.tiangolo.com/advanced/websockets/)
