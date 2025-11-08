from typing import List


def auth_token(client) -> str:
    # Attempt to register; if already exists (400), continue to login
    r = client.post("/auth/register", json={"email": "pageuser@example.com", "password": "secret"})
    assert r.status_code in (200, 400)
    r = client.post("/auth/token", data={"username": "pageuser@example.com", "password": "secret"})
    assert r.status_code == 200
    return r.json()["access_token"]


def test_projects_pagination(client):
    token = auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    # create 3 projects
    names = ["Alpha", "Beta", "Gamma"]
    for n in names:
        r = client.post("/projects/", json={"name": n, "description": n.lower()}, headers=headers)
        assert r.status_code == 201

    # page 1, limit 2 -> 2 items
    r = client.get("/projects/?skip=0&limit=2", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data["skip"] == 0 and data["limit"] == 2
    assert len(data["items"]) == 2

    # page 2 (skip 2), limit 2 -> 1 item remaining
    r = client.get("/projects/?skip=2&limit=2", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data["skip"] == 2 and data["limit"] == 2
    assert len(data["items"]) == 1

    # search filter should match one by name
    r = client.get("/projects/?search=Alp", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == "Alpha"


def test_tasks_filters_and_pagination(client):
    token = auth_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    # create a project
    r = client.post("/projects/", json={"name": "Proj", "description": "desc"}, headers=headers)
    assert r.status_code == 201
    project_id = r.json()["id"]

    # create 15 tasks: 10 todo, 5 done
    for i in range(1, 16):
        status = "done" if i > 10 else "todo"
        r = client.post("/tasks/", json={"title": f"T{i}", "project_id": project_id, "status": status}, headers=headers)
        assert r.status_code == 201

    # limit=10 -> 10 items
    r = client.get(f"/tasks/?project_id={project_id}&skip=0&limit=10", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data["skip"] == 0 and data["limit"] == 10
    assert len(data["items"]) == 10

    # second page -> remaining 5
    r = client.get(f"/tasks/?project_id={project_id}&skip=10&limit=10", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data["skip"] == 10 and data["limit"] == 10
    assert len(data["items"]) == 5

    # filter by status=done -> 5
    r = client.get(f"/tasks/?project_id={project_id}&status=done", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert all(t["status"] == "done" for t in data["items"]) 
    assert len(data["items"]) == 5
