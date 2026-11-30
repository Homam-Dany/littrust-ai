from conftest import TEST_PASSWORD, WRITE_HEADER
from fastapi.testclient import TestClient

API = "/api/v1"


def login(client, email):
    return client.post(f"{API}/auth/login", json={"email": email, "password": TEST_PASSWORD})


def test_admin_routes_require_admin_session(client):
    assert client.get(f"{API}/admin/overview").status_code == 401
    assert login(client, "one@example.com").status_code == 200
    assert client.get(f"{API}/admin/accounts").status_code == 403
    assert client.patch(f"{API}/admin/accounts/1/role", json={"role": "reader"}).status_code == 403
    client.post(f"{API}/auth/logout")
    assert (
        client.post(
            f"{API}/auth/register",
            json={"email": "reader@example.com", "password": TEST_PASSWORD},
        ).status_code
        == 201
    )
    assert client.get(f"{API}/admin/overview").status_code == 403


def test_admin_can_list_and_filter_accounts(client):
    assert login(client, "admin@example.com").status_code == 200
    assert client.get(f"{API}/admin/overview").json() == {
        "readers": 0,
        "researchers": 2,
        "admins": 1,
    }
    page = client.get(f"{API}/admin/accounts", params={"role": "researcher", "limit": 1}).json()
    assert page["total"] == 2
    (account,) = page["items"]
    assert set(account) == {"id", "email", "role"}
    assert account["email"] == "one@example.com"
    assert client.get(f"{API}/admin/accounts", params={"q": "%"}).json()["total"] == 0
    assert client.get(f"{API}/admin/accounts", params={"q": "TWO@"}).json()["total"] == 1


def test_admin_role_changes_revoke_sessions_and_preserve_privileged_accounts(app, client):
    assert login(client, "admin@example.com").status_code == 200
    accounts = client.get(f"{API}/admin/accounts").json()["items"]
    ids = {account["email"]: account["id"] for account in accounts}
    target = f"{API}/admin/accounts/{ids['one@example.com']}/role"
    own = f"{API}/admin/accounts/{ids['admin@example.com']}/role"

    assert client.patch(own, json={"role": "reader"}).status_code == 403
    assert client.patch(target, json={"role": "admin"}).status_code == 422
    assert (
        client.patch(f"{API}/admin/accounts/999/role", json={"role": "reader"}).status_code == 404
    )

    member = TestClient(app, headers=WRITE_HEADER)
    assert login(member, "one@example.com").json()["role"] == "researcher"
    assert client.patch(target, json={"role": "reader"}).json()["role"] == "reader"
    assert member.get(f"{API}/auth/me").status_code == 401
    assert login(member, "one@example.com").json()["role"] == "reader"
    assert member.get(f"{API}/datasets").status_code == 403
    assert client.patch(target, json={"role": "reader"}).status_code == 200
    assert member.get(f"{API}/auth/me").status_code == 200
    assert client.patch(target, json={"role": "researcher"}).status_code == 200
    assert member.get(f"{API}/auth/me").status_code == 401
    assert login(member, "one@example.com").json()["role"] == "researcher"
    assert member.get(f"{API}/datasets").status_code == 200
    assert client.get(f"{API}/datasets").status_code == 403
