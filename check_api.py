import httpx

# Test against the RUNNING server (PostgreSQL)
BASE_URL = "http://127.0.0.1:8000"

# Use the token we got from the running server
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwiZXhwIjoxNzk1OTAwMzk3fQ.BRe8QpefbMfNRJnBt0LGWVMPMZ2adaqlRcQdUoqqLkY"

with httpx.Client() as client:
    # Test /auth/me
    r = client.get(f"{BASE_URL}/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    print(f"/auth/me: {r.status_code} - {r.json()}")

    # Test tasks
    r = client.post(
        f"{BASE_URL}/api/v1/tasks",
        json={"title": "Test Task"},
        headers={"Authorization": f"Bearer {token}"},
    )
    print(f"Create task: {r.status_code} - {r.json()}")
