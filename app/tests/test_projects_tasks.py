def test_create_project_and_task(client):
    # create user and login
    resp = client.post("/auth/register", json={"email": "owner@example.com", "password": "secret"})
    assert resp.status_code == 200

    resp = client.post("/auth/token", data={"username": "owner@example.com", "password": "secret"})
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create project
    resp = client.post("/projects/", json={"name": "Test Project", "description": "desc"}, headers=headers)
    assert resp.status_code == 201
    project = resp.json()
    assert project["name"] == "Test Project"

    # Create task in project (assigned to creator implicitly)
    resp = client.post("/tasks/", json={"title": "Task 1", "project_id": project["id"]}, headers=headers)
    if resp.status_code != 201:
        print("create task response:", resp.status_code, resp.text)
    assert resp.status_code == 201
    task = resp.json()
    assert task["title"] == "Task 1"
