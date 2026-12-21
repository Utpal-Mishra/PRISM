from types import SimpleNamespace

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from enterprise.source_knowledge_api import router
from enterprise.tenancy import get_workspace_access

BASE = "/v1/workspaces/example/knowledge"


def client(role="viewer", clearance="public", authorized=True):
    app = FastAPI()
    app.include_router(router)

    def access():
        if not authorized:
            raise HTTPException(status_code=403, detail="No active membership.")
        return SimpleNamespace(role=role, data_clearance=clearance)

    app.dependency_overrides[get_workspace_access] = access
    return TestClient(app)


def test_catalogue_and_search_api():
    with client() as http:
        assert len(http.get(f"{BASE}/sources").json()["sections"]) == 4
        result = http.post(f"{BASE}/search", json={"query": "exemption"})
        assert result.status_code == 200
        assert result.json()["results"][0]["locator"] == "Article 9(4)"
        assert http.get(f"{BASE}/sources/unknown").status_code == 404
        assert http.post(f"{BASE}/search", json={"query": ""}).status_code == 422
        assert http.post(
            f"{BASE}/search", json={"query": "DPP", "top_k": 6}
        ).status_code == 422


def test_access_denials():
    for kwargs in (
        {"authorized": False}, {"role": "unknown"}, {"clearance": "unknown"}
    ):
        with client(**kwargs) as http:
            assert http.get(f"{BASE}/sources").status_code == 403
            assert http.post(f"{BASE}/search", json={"query": "DPP"}).status_code == 403
