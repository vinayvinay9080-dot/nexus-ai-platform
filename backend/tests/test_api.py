import os
os.environ["DATABASE_URL"] = "sqlite:///./test_nexus.db"
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
client.__enter__()

def auth():
    response = client.post("/auth/login", json={"email":"demo@nexus.ai","password":"demo1234"})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['token']}"}

def test_health_and_auth():
    assert client.get("/health").json()["built_by"] == "Vinay"
    assert client.get("/auth/me", headers=auth()).json()["name"] == "Vinay"

def test_document_search_chat_and_task():
    headers = auth()
    doc = client.post("/documents", headers=headers, json={"title":"Launch Notes","content":"NEXUS AI helps Vinay plan autonomous workflows, search knowledge semantically, monitor execution and export professional reports for students and developers."})
    assert doc.status_code == 201, doc.text
    search = client.post("/search", headers=headers, json={"query":"autonomous workflow reports","limit":3})
    assert search.status_code == 200 and search.json()["results"]
    chat = client.post("/chat", headers=headers, json={"message":"How does NEXUS AI help with workflows?"})
    assert chat.status_code == 200 and chat.json()["answer"]
    task = client.post("/tasks", headers=headers, json={"instruction":"Analyze my knowledge and create a launch report"})
    assert task.status_code == 201 and len(task.json()["steps"]) >= 5
    run = client.post(f"/tasks/{task.json()['id']}/execute", headers=headers)
    assert run.status_code == 200
    final = client.get(f"/tasks/{task.json()['id']}", headers=headers)
    assert final.json()["status"] in {"queued","running","completed"}

def test_api_key_and_admin():
    headers = auth()
    key = client.post("/api-keys", headers=headers, json={"name":"Test key"})
    assert key.status_code == 201 and key.json()["api_key"].startswith("nx_")
    assert client.get("/admin/stats", headers=headers).status_code == 200
