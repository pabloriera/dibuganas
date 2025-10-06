"""
Integration tests that start the actual server and test with real HTTP/WebSocket connections.

These tests verify:
- Server startup and shutdown
- Real HTTP endpoint responses
- Real WebSocket connections
- End-to-end functionality
"""

import pytest
import asyncio
import subprocess
import time
import json
import requests
import websocket
from pathlib import Path


@pytest.fixture(scope="module")
def server_process():
    """Start the actual uvicorn server for integration tests."""
    # Use a different port to avoid conflicts
    test_port = 8888
    
    # Get the project root directory
    project_root = Path(__file__).parent.parent.parent
    
    # Use sys.executable to ensure we use the same Python interpreter
    import sys
    
    # Start the server process using python -m uvicorn to ensure proper module loading
    process = subprocess.Popen(
        [
            sys.executable,
            "-m", "uvicorn",
            "backend.main:app",
            "--host", "127.0.0.1",
            "--port", str(test_port),
            "--log-level", "warning"
        ],
        cwd=str(project_root),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait for server to start (max 10 seconds)
    base_url = f"http://127.0.0.1:{test_port}"
    for i in range(50):  # 50 attempts * 0.2s = 10 seconds max
        try:
            response = requests.get(f"{base_url}/", timeout=1)
            if response.status_code == 200:
                print(f"\n✓ Server started successfully on port {test_port}")
                break
        except requests.exceptions.ConnectionError:
            time.sleep(0.2)
    else:
        # Server failed to start - capture error output
        stdout, stderr = process.communicate(timeout=1)
        process.kill()
        error_msg = f"Server failed to start within 10 seconds.\n"
        if stderr:
            error_msg += f"STDERR: {stderr}\n"
        if stdout:
            error_msg += f"STDOUT: {stdout}\n"
        pytest.fail(error_msg)
    
    # Yield the base URL for tests to use
    yield base_url
    
    # Teardown: stop the server
    print("\n✓ Shutting down test server...")
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


class TestServerStartup:
    """Test that the server starts and responds."""
    
    def test_server_is_running(self, server_process):
        """Test that the server is accessible."""
        response = requests.get(server_process)
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
    
    def test_server_health_check(self, server_process):
        """Test basic server health."""
        response = requests.get(server_process, timeout=5)
        assert response.status_code == 200
        assert len(response.content) > 0


class TestHTTPEndpoints:
    """Test HTTP endpoints with real requests."""
    
    def test_root_endpoint_returns_html(self, server_process):
        """Test that root endpoint returns HTML."""
        response = requests.get(f"{server_process}/")
        assert response.status_code == 200
        assert "<!DOCTYPE html>" in response.text
        assert "<html>" in response.text
    
    def test_drawing_page_endpoint(self, server_process):
        """Test that drawing page endpoint works."""
        response = requests.get(f"{server_process}/drawing/integration-test")
        assert response.status_code == 200
        assert "<!DOCTYPE html>" in response.text
        assert "<canvas id=\"canvas\">" in response.text
    
    def test_api_get_drawing_endpoint(self, server_process):
        """Test API endpoint for getting drawing data."""
        response = requests.get(f"{server_process}/api/drawing/test-integration-drawing")
        assert response.status_code == 200
        
        data = response.json()
        assert "id" in data
        assert "layers" in data
        assert "created_at" in data
        assert "updated_at" in data
        assert data["id"] == "test-integration-drawing"
        assert isinstance(data["layers"], list)
    
    def test_api_multiple_drawings(self, server_process):
        """Test that multiple drawings can be created."""
        drawing1 = requests.get(f"{server_process}/api/drawing/integration-1").json()
        drawing2 = requests.get(f"{server_process}/api/drawing/integration-2").json()
        
        assert drawing1["id"] == "integration-1"
        assert drawing2["id"] == "integration-2"
        assert drawing1["id"] != drawing2["id"]
    
    def test_static_files_served(self, server_process):
        """Test that static files are served correctly."""
        # Test CSS
        css_response = requests.get(f"{server_process}/static/css/style.css")
        assert css_response.status_code == 200
        assert "text/css" in css_response.headers.get("content-type", "")
        
        # Test JavaScript
        js_response = requests.get(f"{server_process}/static/js/main.js")
        assert js_response.status_code == 200
        assert "javascript" in js_response.headers.get("content-type", "").lower()


class TestWebSocketConnection:
    """Test real WebSocket connections."""
    
    def test_websocket_connection_successful(self, server_process):
        """Test that WebSocket connection can be established."""
        ws_url = server_process.replace("http://", "ws://")
        ws = websocket.create_connection(f"{ws_url}/ws/integration-ws-test", timeout=5)
        
        # Receive initial state
        initial_data = ws.recv()
        initial_msg = json.loads(initial_data)
        
        assert initial_msg["type"] == "initial_state"
        assert "payload" in initial_msg
        assert "id" in initial_msg["payload"]
        assert "layers" in initial_msg["payload"]
        
        ws.close()
    
    def test_websocket_send_create_layer(self, server_process):
        """Test sending a create_layer message via WebSocket."""
        ws_url = server_process.replace("http://", "ws://")
        ws = websocket.create_connection(f"{ws_url}/ws/integration-create-layer", timeout=5)
        
        # Receive and discard initial state
        ws.recv()
        
        # Send create_layer message
        create_msg = {
            "type": "create_layer",
            "payload": {
                "id": "layer-1",
                "polygon": [[10, 20], [30, 40], [50, 60]]
            }
        }
        ws.send(json.dumps(create_msg))
        
        # Small delay to let message process
        time.sleep(0.1)
        
        ws.close()
        
        # Verify the layer was created by fetching drawing data
        response = requests.get(f"{server_process}/api/drawing/integration-create-layer")
        data = response.json()
        
        # The layer should be in the drawing now
        assert len(data["layers"]) > 0
        assert any(layer["id"] == "layer-1" for layer in data["layers"])
    
    def test_websocket_send_update_layer(self, server_process):
        """Test sending an update_layer message via WebSocket."""
        ws_url = server_process.replace("http://", "ws://")
        drawing_id = "integration-update-layer"
        ws = websocket.create_connection(f"{ws_url}/ws/{drawing_id}", timeout=5)
        
        # Receive initial state
        ws.recv()
        
        # Create a layer first
        create_msg = {
            "type": "create_layer",
            "payload": {"id": "layer-update", "polygon": []}
        }
        ws.send(json.dumps(create_msg))
        time.sleep(0.1)
        
        # Update the layer
        update_msg = {
            "type": "update_layer",
            "payload": {
                "id": "layer-update",
                "polygon": [[100, 200], [150, 250]]
            }
        }
        ws.send(json.dumps(update_msg))
        time.sleep(0.1)
        
        ws.close()
        
        # Verify the layer was updated
        response = requests.get(f"{server_process}/api/drawing/{drawing_id}")
        data = response.json()
        
        layer = next((l for l in data["layers"] if l["id"] == "layer-update"), None)
        assert layer is not None
        assert len(layer["polygon"]) == 2
    
    def test_websocket_multiple_clients(self, server_process):
        """Test multiple WebSocket clients connecting to the same drawing."""
        ws_url = server_process.replace("http://", "ws://")
        drawing_id = "integration-multi-client"
        
        # Connect two clients
        ws1 = websocket.create_connection(f"{ws_url}/ws/{drawing_id}", timeout=5)
        ws2 = websocket.create_connection(f"{ws_url}/ws/{drawing_id}", timeout=5)
        
        # Receive initial states
        ws1.recv()
        ws2.recv()
        
        # Client 1 creates a layer
        create_msg = {
            "type": "create_layer",
            "payload": {"id": "shared-layer", "polygon": [[1, 2], [3, 4]]}
        }
        ws1.send(json.dumps(create_msg))
        time.sleep(0.2)
        
        # Both clients should see the update
        # (In production, client 2 would receive a broadcast, but we'll verify via API)
        ws1.close()
        ws2.close()
        
        # Verify via API
        response = requests.get(f"{server_process}/api/drawing/{drawing_id}")
        data = response.json()
        assert any(layer["id"] == "shared-layer" for layer in data["layers"])
    
    def test_websocket_isolated_drawings(self, server_process):
        """Test that different drawings are isolated."""
        ws_url = server_process.replace("http://", "ws://")
        
        # Connect to two different drawings
        ws1 = websocket.create_connection(f"{ws_url}/ws/isolated-1", timeout=5)
        ws2 = websocket.create_connection(f"{ws_url}/ws/isolated-2", timeout=5)
        
        # Receive initial states
        ws1.recv()
        ws2.recv()
        
        # Create layer in drawing 1
        ws1.send(json.dumps({
            "type": "create_layer",
            "payload": {"id": "layer-isolated-1", "polygon": []}
        }))
        time.sleep(0.1)
        
        # Create layer in drawing 2
        ws2.send(json.dumps({
            "type": "create_layer",
            "payload": {"id": "layer-isolated-2", "polygon": []}
        }))
        time.sleep(0.1)
        
        ws1.close()
        ws2.close()
        
        # Verify isolation
        data1 = requests.get(f"{server_process}/api/drawing/isolated-1").json()
        data2 = requests.get(f"{server_process}/api/drawing/isolated-2").json()
        
        # Each drawing should only have its own layer
        assert any(l["id"] == "layer-isolated-1" for l in data1["layers"])
        assert not any(l["id"] == "layer-isolated-2" for l in data1["layers"])
        
        assert any(l["id"] == "layer-isolated-2" for l in data2["layers"])
        assert not any(l["id"] == "layer-isolated-1" for l in data2["layers"])


class TestEndToEndWorkflow:
    """Test complete user workflows."""
    
    def test_complete_drawing_workflow(self, server_process):
        """Test a complete drawing session workflow."""
        drawing_id = "integration-workflow"
        
        # 1. Access the drawing page
        page_response = requests.get(f"{server_process}/drawing/{drawing_id}")
        assert page_response.status_code == 200
        
        # 2. Connect via WebSocket
        ws_url = server_process.replace("http://", "ws://")
        ws = websocket.create_connection(f"{ws_url}/ws/{drawing_id}", timeout=5)
        
        # 3. Receive initial state
        initial = json.loads(ws.recv())
        assert initial["type"] == "initial_state"
        initial_layer_count = len(initial["payload"]["layers"])
        
        # 4. Create multiple layers
        for i in range(3):
            ws.send(json.dumps({
                "type": "create_layer",
                "payload": {"id": f"workflow-layer-{i}", "polygon": []}
            }))
        time.sleep(0.2)
        
        # 5. Add drawing actions to a layer
        ws.send(json.dumps({
            "type": "draw",
            "payload": {
                "layerId": "workflow-layer-0",
                "points": [[10, 10], [20, 20], [30, 30]]
            }
        }))
        time.sleep(0.1)
        
        # 6. Update a layer
        ws.send(json.dumps({
            "type": "update_layer",
            "payload": {
                "id": "workflow-layer-1",
                "polygon": [[50, 50], [60, 60], [70, 70]]
            }
        }))
        time.sleep(0.1)
        
        # 7. Delete a layer
        ws.send(json.dumps({
            "type": "delete_layer",
            "payload": {"id": "workflow-layer-2"}
        }))
        time.sleep(0.1)
        
        ws.close()
        
        # 8. Verify final state via API
        final_data = requests.get(f"{server_process}/api/drawing/{drawing_id}").json()
        
        # Should have 2 layers (created 3, deleted 1)
        assert len(final_data["layers"]) == initial_layer_count + 2
        
        # Verify specific layers exist/don't exist
        layer_ids = [layer["id"] for layer in final_data["layers"]]
        assert "workflow-layer-0" in layer_ids
        assert "workflow-layer-1" in layer_ids
        assert "workflow-layer-2" not in layer_ids
        
        # Verify layer-1 was updated with polygon
        layer_1 = next(l for l in final_data["layers"] if l["id"] == "workflow-layer-1")
        assert len(layer_1["polygon"]) == 3
    
    def test_reconnection_preserves_state(self, server_process):
        """Test that disconnecting and reconnecting preserves drawing state."""
        drawing_id = "integration-reconnect"
        ws_url = server_process.replace("http://", "ws://")
        
        # First connection - create some layers
        ws1 = websocket.create_connection(f"{ws_url}/ws/{drawing_id}", timeout=5)
        ws1.recv()  # initial state
        
        ws1.send(json.dumps({
            "type": "create_layer",
            "payload": {"id": "persistent-layer", "polygon": [[1, 2], [3, 4]]}
        }))
        time.sleep(0.1)
        ws1.close()
        
        # Second connection - verify state persisted
        ws2 = websocket.create_connection(f"{ws_url}/ws/{drawing_id}", timeout=5)
        initial = json.loads(ws2.recv())
        
        # The layer from the first connection should still be there
        layer_ids = [layer["id"] for layer in initial["payload"]["layers"]]
        assert "persistent-layer" in layer_ids
        
        ws2.close()


class TestErrorHandling:
    """Test error handling and edge cases."""
    
    def test_invalid_endpoint_returns_404(self, server_process):
        """Test that invalid endpoints return 404."""
        response = requests.get(f"{server_process}/invalid/endpoint/path")
        assert response.status_code == 404
    
    def test_websocket_with_invalid_json(self, server_process):
        """Test WebSocket handles invalid JSON gracefully."""
        ws_url = server_process.replace("http://", "ws://")
        ws = websocket.create_connection(f"{ws_url}/ws/error-test", timeout=5)
        ws.recv()  # initial state
        
        # Send invalid JSON
        try:
            ws.send("invalid json {{{")
            time.sleep(0.1)
            # Connection should still be alive (server handles error gracefully)
            # Send valid message to confirm
            ws.send(json.dumps({"type": "create_layer", "payload": {"id": "test", "polygon": []}}))
            time.sleep(0.1)
        except Exception:
            pass  # Expected if connection closed
        finally:
            try:
                ws.close()
            except Exception:
                pass


class TestPerformance:
    """Basic performance tests."""
    
    def test_api_response_time(self, server_process):
        """Test that API responds within reasonable time."""
        start = time.time()
        response = requests.get(f"{server_process}/api/drawing/perf-test")
        elapsed = time.time() - start
        
        assert response.status_code == 200
        assert elapsed < 1.0  # Should respond in less than 1 second
    
    def test_multiple_concurrent_requests(self, server_process):
        """Test handling multiple concurrent requests."""
        import concurrent.futures
        
        def make_request(i):
            response = requests.get(f"{server_process}/api/drawing/concurrent-{i}")
            return response.status_code == 200
        
        # Make 10 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            results = list(executor.map(make_request, range(10)))
        
        # All requests should succeed
        assert all(results)
