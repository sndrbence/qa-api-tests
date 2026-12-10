import pytest

from tests.conftest import PASSWORD, USERNAME


@pytest.mark.auth
def test_valid_credentials_return_token(client):
    response = client.create_token(USERNAME, PASSWORD)
    assert response.status_code == 200
    token = response.json().get("token")
    assert isinstance(token, str) and len(token) > 0


@pytest.mark.auth
@pytest.mark.negative
@pytest.mark.parametrize(
    "username, password",
    [
        ("admin", "rossz-jelszo"),
        ("nemletezo", "password123"),
        ("", ""),
    ],
    ids=["wrong-password", "unknown-user", "empty-credentials"],
)
def test_invalid_credentials_are_rejected(client, username, password):
    response = client.create_token(username, password)
    body = response.json()
    assert "token" not in body
    assert body.get("reason") == "Bad credentials"


@pytest.mark.auth
@pytest.mark.negative
@pytest.mark.xfail(reason="BUG: hibás belépésnél 200 OK jön 401 Unauthorized helyett", strict=True)
def test_invalid_credentials_return_401(client):
    response = client.create_token("admin", "rossz-jelszo")
    assert response.status_code == 401
