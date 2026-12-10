import jsonschema
import pytest

from api.schemas import BOOKING_IDS_SCHEMA, BOOKING_SCHEMA, CREATE_BOOKING_SCHEMA


@pytest.mark.crud
def test_get_booking_ids_returns_list(client):
    response = client.get_booking_ids()
    assert response.status_code == 200
    jsonschema.validate(response.json(), BOOKING_IDS_SCHEMA)


@pytest.mark.crud
def test_create_booking(client, token, booking_payload):
    response = client.create_booking(booking_payload)
    assert response.status_code == 200
    body = response.json()
    jsonschema.validate(body, CREATE_BOOKING_SCHEMA)
    assert body["booking"] == booking_payload
    client.delete_booking(body["bookingid"], token)  # takarítás


@pytest.mark.crud
def test_get_booking_by_id(client, created_booking):
    booking_id, payload = created_booking
    response = client.get_booking(booking_id)
    assert response.status_code == 200
    jsonschema.validate(response.json(), BOOKING_SCHEMA)
    assert response.json() == payload


@pytest.mark.crud
def test_filter_bookings_by_name(client, created_booking):
    booking_id, payload = created_booking
    response = client.get_booking_ids(firstname=payload["firstname"], lastname=payload["lastname"])
    assert response.status_code == 200
    ids = [item["bookingid"] for item in response.json()]
    assert booking_id in ids


@pytest.mark.crud
def test_full_update_booking(client, token, created_booking):
    booking_id, payload = created_booking
    updated = {**payload, "firstname": "Módosított", "totalprice": 999}
    response = client.update_booking(booking_id, updated, token)
    assert response.status_code == 200
    assert response.json() == updated
    # Ellenőrizzük, hogy tényleg el is mentette
    assert client.get_booking(booking_id).json() == updated


@pytest.mark.crud
def test_partial_update_booking(client, token, created_booking):
    booking_id, payload = created_booking
    response = client.partial_update_booking(booking_id, {"additionalneeds": "Dinner"}, token)
    assert response.status_code == 200
    body = response.json()
    assert body["additionalneeds"] == "Dinner"
    assert body["firstname"] == payload["firstname"]  # a többi mező nem változott


@pytest.mark.crud
def test_delete_booking(client, token, booking_payload):
    booking_id = client.create_booking(booking_payload).json()["bookingid"]
    response = client.delete_booking(booking_id, token)
    assert response.status_code == 201  # a Restful Booker 201-et ad törlésre
    assert client.get_booking(booking_id).status_code == 404
