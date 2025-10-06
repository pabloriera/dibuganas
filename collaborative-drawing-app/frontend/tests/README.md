# Frontend Testing Guide

This directory contains tests for the frontend JavaScript code.

## Running Frontend Tests

### Browser-based Tests

Open the test runner in your browser:

```bash
# Start the server first
cd collaborative-drawing-app
uvicorn backend.main:app --host 0.0.0.0 --port 8000

# Then open in your browser:
# http://localhost:8000/static/../tests/test_runner.html
```

Or simply open `test_runner.html` directly in your browser.

### Test Coverage

The test suite covers:

1. **CanvasManager Tests**
   - Initialization
   - Layer creation and management
   - Polygon point operations
   - Point-in-polygon detection
   - Layer selection and visibility
   - State loading
   - Drawing tool settings

2. **WebSocketClient Tests**
   - Class structure verification
   - Method availability checks

3. **Utility Functions Tests**
   - Mathematical operations
   - Helper functions

4. **Integration Tests**
   - Complete workflows
   - Multiple layer management
   - Mode switching

## Manual Testing

For comprehensive testing, you should also perform manual tests:

1. **Multi-user Collaboration**
   - Open the same drawing URL in multiple browser windows
   - Create layers in one window
   - Verify they appear in other windows
   - Draw in one window and verify it appears in others

2. **Touch Support**
   - Test on mobile devices or use browser dev tools to simulate touch
   - Verify polygon creation works with touch
   - Verify drawing works with touch

3. **Keyboard Shortcuts**
   - Test all keyboard shortcuts (1-9, Q-P, L, D, N, E, etc.)
   - Verify they work correctly in both modes

4. **Persistence**
   - Create a drawing
   - Restart the server
   - Verify the drawing is restored

## Adding New Tests

To add new tests, edit `test_runner.html` and add new test functions following the existing pattern:

```javascript
runner.test('Test Name', () => {
    // Your test code
    runner.assertEqual(actual, expected, 'Error message');
});
```

## Known Limitations

- WebSocket tests require a running server and can't fully test real-time collaboration
- Some UI interactions require manual testing
- Browser-specific features may behave differently across browsers
