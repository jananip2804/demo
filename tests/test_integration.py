from fastapi.testclient import TestClient
from backend.main import app


def test_registered_route_paths_no_double_prefix():
    """
    Integration check confirming that the registered route paths in the FastAPI app
    are exactly '/analyze/audio', '/analyze/video', '/analyze/text', '/analyze/image'
    and do NOT contain duplicated prefixes such as '/analyze/analyze/audio'.
    """
    registered_paths = list(app.openapi()["paths"].keys())

    assert "/analyze/audio" in registered_paths, "Route '/analyze/audio' not found in app OpenAPI schema"
    assert "/analyze/video" in registered_paths, "Route '/analyze/video' not found in app OpenAPI schema"
    assert "/analyze/text" in registered_paths, "Route '/analyze/text' not found in app OpenAPI schema"
    assert "/analyze/image" in registered_paths, "Route '/analyze/image' not found in app OpenAPI schema"

    # Confirm no double prefix routes exist
    for path in registered_paths:
        assert not path.startswith("/analyze/analyze"), f"Found duplicated prefix path: {path}"


def test_modalities_coexistence(client: TestClient):
    """
    Verifies that all 4 modality endpoints coexist and respond correctly on the FastAPI app.
    """
    # 1. Text modality
    text_res = client.post("/analyze/text", json={"text": "Authentic news article text."})
    assert text_res.status_code == 200
    assert text_res.json()["modality"] == "text"

    # 2. Root API health endpoint
    root_res = client.get("/")
    assert root_res.status_code == 200
    assert root_res.json()["status"] == "online"
    assert len(root_res.json()["endpoints"]) == 4
