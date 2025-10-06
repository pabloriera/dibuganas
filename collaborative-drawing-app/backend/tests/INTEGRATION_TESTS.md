# Integration Tests - Real Server Testing

## Overview

This document describes the integration test suite (`test_integration.py`) that starts an actual uvicorn server and tests it with real HTTP requests and WebSocket connections.

## What Makes These Tests Different?

### Unit Tests (test_main.py, test_drawings_db.py, test_persistence.py)
- Use FastAPI's `TestClient` for simulated requests
- No actual server process running
- Fast execution (< 1 second for 50 tests)
- Good for testing individual components

### Integration Tests (test_integration.py)  
- **Start a real uvicorn server process**
- **Send actual HTTP requests via `requests` library**
- **Establish real WebSocket connections via `websocket-client`**
- Test the complete stack end-to-end
- Verify server startup, networking, and shutdown
- Slower but more realistic (~ 2-3 seconds for 18 tests)

## Test Coverage

### 1. Server Startup (2 tests)
- ✅ `test_server_is_running` - Verifies server starts and responds
- ✅ `test_server_health_check` - Basic health verification

### 2. HTTP Endpoints (5 tests)
- ✅ `test_root_endpoint_returns_html` - Root page serves HTML
- ✅ `test_drawing_page_endpoint` - Drawing pages work
- ✅ `test_api_get_drawing_endpoint` - API returns drawing JSON
- ✅ `test_api_multiple_drawings` - Multiple drawings are isolated
- ✅ `test_static_files_served` - CSS and JS files are served

### 3. WebSocket Connections (5 tests)
- ✅ `test_websocket_connection_successful` - WebSocket connects and receives initial state
- ✅ `test_websocket_send_create_layer` - Create layer message works end-to-end
- ✅ `test_websocket_send_update_layer` - Update layer message works
- ✅ `test_websocket_multiple_clients` - Multiple clients can connect
- ✅ `test_websocket_isolated_drawings` - Different drawings are properly isolated

### 4. End-to-End Workflows (2 tests)
- ✅ `test_complete_drawing_workflow` - Full user workflow (connect, create, update, delete layers)
- ✅ `test_reconnection_preserves_state` - State persists across connections

### 5. Error Handling (2 tests)
- ✅ `test_invalid_endpoint_returns_404` - Invalid URLs return 404
- ✅ `test_websocket_with_invalid_json` - Server handles bad WebSocket messages

### 6. Performance (2 tests)
- ✅ `test_api_response_time` - API responds in < 1 second
- ✅ `test_multiple_concurrent_requests` - Handles 10 concurrent requests

## How It Works

### Server Fixture
```python
@pytest.fixture(scope="module")
def server_process():
    # Starts uvicorn on port 8888
    # Waits for server to be ready (up to 10 seconds)
    # Yields base URL for tests
    # Automatically shuts down after all tests
```

**Key Features:**
- Uses `scope="module"` so server starts once for all tests
- Runs on port 8888 to avoid conflicts
- Uses `sys.executable` to use the correct Python interpreter
- Captures stdout/stderr for debugging
- Graceful shutdown with proper cleanup

### Real HTTP Requests
```python
import requests
response = requests.get(f"{server_process}/api/drawing/test")
data = response.json()
```

### Real WebSocket Connections
```python
import websocket
ws = websocket.create_connection(f"ws://127.0.0.1:8888/ws/drawing-id")
initial_state = json.loads(ws.recv())
ws.send(json.dumps({"type": "create_layer", "payload": {...}}))
```

## Running the Integration Tests

```bash
# Run only integration tests
pytest backend/tests/test_integration.py -v

# Run with output visible
pytest backend/tests/test_integration.py -v -s

# Run specific test
pytest backend/tests/test_integration.py::TestServerStartup::test_server_is_running -v

# Run all tests (unit + integration)
pytest backend/tests/ -v
```

## Benefits of Integration Tests

### 1. **Real-World Validation**
- Tests actual server startup process
- Verifies network binding and port availability
- Tests real WebSocket protocol (not TestClient simulation)
- Catches issues that unit tests might miss

### 2. **End-to-End Confidence**
- Complete request/response cycle
- Real serialization/deserialization
- Actual async message handling
- True multi-client scenarios

### 3. **Production Simulation**
- Same code path as production
- Real uvicorn server behavior
- Actual HTTP protocol handling
- WebSocket connection lifecycle

### 4. **CI/CD Ready**
- Smoke tests before deployment
- Verify server starts in different environments
- Test complete stack integration
- Catch deployment issues early

## Dependencies

### Required Packages
```
requests>=2.31.0        # HTTP client for integration tests
websocket-client>=1.6.0  # WebSocket client for integration tests
```

### Why These Libraries?
- **`requests`**: Industry-standard HTTP client, synchronous (easy to use in tests)
- **`websocket-client`**: Simple WebSocket client, works well for testing

## Performance Characteristics

| Test Suite | Tests | Time | Speed per Test |
|------------|-------|------|----------------|
| Unit Tests | 50 | ~0.5s | 10ms |
| Integration Tests | 18 | ~2.3s | 128ms |
| **Total** | **68** | **~2.8s** | **41ms** |

Integration tests are ~13x slower than unit tests, but still very fast for CI/CD pipelines.

## Important Notes

### 1. Port Usage
- Tests use port **8888** to avoid conflicts with default port 8000
- If port 8888 is in use, tests will fail
- Server fixture automatically cleans up on exit

### 2. Test Isolation
- Each test uses unique drawing IDs
- Server state persists across tests (by design)
- `scope="module"` means one server for all tests

### 3. Timeouts
- Server startup timeout: 10 seconds
- HTTP request timeout: 1-5 seconds
- WebSocket connect timeout: 5 seconds

### 4. Module Imports
- Server must use absolute imports (`backend.module`)
- Required for uvicorn to load modules correctly
- Different from relative imports used in unit tests

## Debugging Failed Integration Tests

### Server Won't Start
1. Check if port 8888 is already in use: `lsof -i :8888`
2. Look at stderr output in test failure message
3. Verify all imports use `backend.` prefix
4. Check that uvicorn is installed in venv

### Tests Timeout
1. Increase timeout values if server is slow to start
2. Check system resources (CPU, memory)
3. Verify no firewall blocking localhost connections

### WebSocket Tests Fail
1. Ensure `websocket-client` is installed (not `websockets`)
2. Check WebSocket URL format: `ws://` not `http://`
3. Verify drawing IDs are unique per test

## Future Enhancements

Potential additions to the integration test suite:

- [ ] **Load Testing**: Test with 100+ concurrent clients
- [ ] **Browser Automation**: Selenium/Playwright for frontend testing
- [ ] **Docker Integration**: Test in containerized environment
- [ ] **Network Failure Simulation**: Test reconnection logic
- [ ] **Database Persistence**: Test file I/O under load
- [ ] **Memory Profiling**: Monitor memory usage during tests
- [ ] **Response Time Metrics**: Track P50, P95, P99 latencies

## Conclusion

The integration test suite provides **critical end-to-end validation** that complements the unit tests. Together, they ensure:

✅ **Individual components work correctly** (unit tests)  
✅ **The complete system works together** (integration tests)  
✅ **Real-world scenarios are covered** (integration tests)  
✅ **Fast feedback during development** (both test suites)

**Total Test Coverage: 68 tests, 100% passing, < 3 seconds execution time**
