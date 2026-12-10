"""Közös fixture-ök: API-kliens, token, tesztadat és egy létrehozott foglalás."""
import os
import uuid

import pytest

from api.client import BookerClient

# A Restful Booker nyilvános demó-hitelesítő adatai (a dokumentációjában szerepelnek).
# Környezeti változóval felülírhatók.
USERNAME = os.getenv("BOOKER_USERNAME", "admin")
PASSWORD = os.getenv("BOOKER_PASSWORD", "password123")


@pytest.fixture(scope="session")
def client() -> BookerClient:
    return BookerClient()


@pytest.fixture(scope="session")
def token(client) -> str:
    response = client.create_token(USERNAME, PASSWORD)
    assert response.status_code == 200, response.text
    value = response.json().get("token")
    assert value, f"Nem jött token: {response.text}"
    return value


@pytest.fixture
def booking_payload() -> dict:
    # Egyedi név, hogy a szűrős tesztek biztosan a saját adatunkat találják meg
    unique = uuid.uuid4().hex[:8]
    return {
        "firstname": f"Teszt{unique}",
        "lastname": "Elek",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {"checkin": "2027-01-10", "checkout": "2027-01-15"},
        "additionalneeds": "Breakfast",
    }


@pytest.fixture
def created_booking(client, token, booking_payload):
    """Létrehoz egy foglalást a teszt előtt, és utána takarít (törli)."""
    response = client.create_booking(booking_payload)
    assert response.status_code == 200, response.text
    booking_id = response.json()["bookingid"]
    yield booking_id, booking_payload
    client.delete_booking(booking_id, token)
