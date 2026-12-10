import pytest


@pytest.mark.smoke
def test_ping_returns_201(client):
    """Az API elérhető. (A Restful Booker szándékosan 201-et ad a /ping-re.)"""
    response = client.ping()
    assert response.status_code == 201


@pytest.mark.smoke
def test_response_time_is_acceptable(client):
    response = client.ping()
    assert response.elapsed.total_seconds() < 5
