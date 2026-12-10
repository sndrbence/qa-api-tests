# Restful Booker – API Test Automation

Automated API test suite for the public [Restful Booker](https://restful-booker.herokuapp.com/apidoc/index.html) API, written in **Python + pytest**.

[![API Tests](https://github.com/sndrbence/qa-api-tests/actions/workflows/api-tests.yml/badge.svg)](https://github.com/sndrbence/qa-api-tests/actions/workflows/api-tests.yml)

## What is covered

| Area | Tests |
|------|-------|
| **Health** | API availability, response time |
| **Auth** | Valid token creation, invalid / empty credentials (parametrized) |
| **CRUD** | Create, read, filter, full update (PUT), partial update (PATCH), delete |
| **Negative** | 404 for missing resources, 403 without / with invalid token, invalid payloads |
| **Contract** | JSON Schema validation of response bodies |

**20 tests** – 17 passing, 3 marked as known bugs (`xfail`).

## Bugs found

| # | Endpoint | Expected | Actual |
|---|----------|----------|--------|
| 1 | `POST /auth` with wrong password | `401 Unauthorized` | `200 OK` with `{"reason": "Bad credentials"}` |
| 2 | `POST /booking` with missing required fields | `400 Bad Request` | `500 Internal Server Error` |
| 3 | `POST /booking` with checkout before checkin | `400 Bad Request` | `200 OK` – invalid booking is saved |

These are tracked with `@pytest.mark.xfail(strict=True)`, so the suite alerts us if the behaviour ever changes.

## Project structure

```
api/
  client.py      # thin API client (all endpoints in one place)
  schemas.py     # JSON schemas for response validation
tests/
  conftest.py    # fixtures: client, auth token, test data, setup/teardown
  test_health.py
  test_auth.py
  test_booking_crud.py
  test_booking_negative.py
.github/workflows/api-tests.yml   # CI: runs on every push + daily
```

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
pytest                          # all tests
pytest -m smoke                 # only smoke tests
pytest -m negative              # only negative tests
pytest --html=report.html --self-contained-html   # HTML report
```

Configuration via environment variables: `BASE_URL`, `BOOKER_USERNAME`, `BOOKER_PASSWORD`
(defaults are the public demo values from the API documentation).

## Techniques used

- Fixtures with **setup / teardown** (each test creates and cleans up its own data)
- **Parametrized** tests for multiple input combinations
- **JSON Schema** contract validation
- Test **markers** for selective runs (smoke / auth / crud / negative)
- Unique test data to keep tests independent
- **CI pipeline** with GitHub Actions and HTML report artifact
