import pytest


@pytest.mark.negative
def test_get_nonexistent_booking_returns_404(client):
    response = client.get_booking(999999999)
    assert response.status_code == 404


@pytest.mark.negative
def test_update_without_token_is_forbidden(client, created_booking):
    booking_id, payload = created_booking
    response = client.update_booking(booking_id, {**payload, "firstname": "Hacker"})
    assert response.status_code == 403
    assert client.get_booking(booking_id).json()["firstname"] == payload["firstname"]


@pytest.mark.negative
def test_update_with_invalid_token_is_forbidden(client, created_booking):
    booking_id, payload = created_booking
    response = client.partial_update_booking(booking_id, {"firstname": "Hacker"}, token="hamis-token")
    assert response.status_code == 403


@pytest.mark.negative
def test_delete_without_token_is_forbidden(client, created_booking):
    booking_id, _ = created_booking
    response = client.delete_booking(booking_id)
    assert response.status_code == 403
    assert client.get_booking(booking_id).status_code == 200  # nem törlődött


@pytest.mark.negative
@pytest.mark.xfail(reason="BUG: hiányzó kötelező mezőre 500 Internal Server Error jön 400 helyett", strict=True)
def test_create_booking_with_missing_fields_returns_400(client):
    response = client.create_booking({"firstname": "Csak", "lastname": "Nev"})
    assert response.status_code == 400


@pytest.mark.negative
@pytest.mark.xfail(reason="BUG: a checkout dátum lehet korábbi a checkinnél, az API mégis elfogadja", strict=True)
def test_checkout_before_checkin_is_rejected(client, booking_payload):
    booking_payload["bookingdates"] = {"checkin": "2027-01-15", "checkout": "2027-01-10"}
    response = client.create_booking(booking_payload)
    assert response.status_code == 400
