"""Quality-gate API tests: register / login / home / wrong password.

Run against a deployed instance:
    BASE_URL=http://127.0.0.1:18080 pytest api-tests -v
Exit code 0 = gate PASS, non-zero = gate FAIL (pipeline rolls back).
"""


def test_register(base_url, session, credentials):
    r = session.post(f"{base_url}/register", data=credentials, timeout=10)
    assert r.status_code == 200, f"register failed: {r.status_code} {r.text}"


def test_login_correct_password(base_url, session, credentials):
    r = session.post(f"{base_url}/login", data=credentials, timeout=10)
    assert r.status_code == 200, f"login failed: {r.status_code} {r.text}"
    assert "登录成功" in r.text


def test_home_with_session_cookie(base_url, session):
    r = session.get(f"{base_url}/", timeout=10)
    assert r.status_code == 200
    assert "登录成功" in r.text, "home page does not show logged-in state"


def test_login_wrong_password_rejected(base_url, credentials):
    import requests

    r = requests.post(
        f"{base_url}/login",
        data={"username": credentials["username"], "password": "wrong-password"},
        timeout=10,
    )
    assert r.status_code == 401, f"wrong password not rejected: {r.status_code}"
