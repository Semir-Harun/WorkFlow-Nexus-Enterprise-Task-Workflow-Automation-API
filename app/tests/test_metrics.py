def test_metrics_endpoint_available(client):
    r = client.get("/metrics")
    # Should return 200 and contain Prometheus HELP/TYPE headers
    assert r.status_code == 200
    body = r.text
    assert "# HELP" in body and "# TYPE" in body

def test_counters_increment(client):
    # register user
    client.post("/auth/register", json={"email": "metrics@example.com", "password": "secret"})
    # create project & task requires auth token
    token_resp = client.post("/auth/token", data={"username": "metrics@example.com", "password": "secret"})
    access = token_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {access}"}
    # create project
    pr = client.post("/projects/", json={"name": "MProj", "description": "demo"}, headers=headers)
    project_id = pr.json()["id"]
    # create task
    client.post("/tasks/", json={"title": "MTask", "status": "open", "project_id": project_id}, headers=headers)

    m = client.get("/metrics")
    text = m.text
    assert "wf_user_registered_total" in text
    assert "wf_project_created_total" in text
    assert "wf_task_created_total" in text
