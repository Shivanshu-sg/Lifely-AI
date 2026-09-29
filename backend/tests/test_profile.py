from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def create_test_user():
    """
    Register a new user and return the access token.
    A unique email is used for every test.
    """

    email = f"test_{uuid4()}@example.com"
    password = "TestPassword123"

    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 201

    return response.json()["access_token"]


def auth_headers(token):
    return {
        "Authorization": f"Bearer {token}"
    }


def test_create_profile():

    token = create_test_user()

    response = client.post(
        "/profile",
        headers=auth_headers(token),
        json={
            "display_name": "Test User",
            "dob": "2000-01-15",
            "disability_type": "Physical disability",
            "profession": "Data Science Student",
            "mobility_type": "Wheelchair",
            "assistive_device": "Powered wheelchair",
            "accessibility_notes": "Prefer step-free entrances.",
            "routine_description": "Usually active in the morning.",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["display_name"] == "Test User"
    assert data["disability_type"] == "Physical disability"
    assert data["profession"] == "Data Science Student"
    assert data["mobility_type"] == "Wheelchair"
    assert data["assistive_device"] == "Powered wheelchair"


def test_get_profile():

    token = create_test_user()

    # Create profile first
    create_response = client.post(
        "/profile",
        headers=auth_headers(token),
        json={
            "display_name": "Test User",
            "dob": "2000-01-15",
            "disability_type": "Physical disability",
            "profession": "Student",
            "mobility_type": "Wheelchair",
            "assistive_device": "Powered wheelchair",
            "accessibility_notes": "No stairs.",
            "routine_description": "Morning routine.",
        },
    )

    assert create_response.status_code == 201

    # Get profile
    response = client.get(
        "/profile",
        headers=auth_headers(token),
    )

    assert response.status_code == 200

    data = response.json()

    assert data["display_name"] == "Test User"
    assert data["profession"] == "Student"
    assert data["mobility_type"] == "Wheelchair"


def test_get_profile_not_found():

    token = create_test_user()

    response = client.get(
        "/profile",
        headers=auth_headers(token),
    )

    assert response.status_code == 404

    assert response.json()["detail"] == "Profile not found."


def test_create_duplicate_profile():

    token = create_test_user()

    profile_data = {
        "display_name": "Test User",
        "dob": "2000-01-15",
        "disability_type": "Physical disability",
        "profession": "Student",
        "mobility_type": "Wheelchair",
        "assistive_device": "Powered wheelchair",
        "accessibility_notes": "No stairs.",
        "routine_description": "Morning routine.",
    }

    # First profile
    response = client.post(
        "/profile",
        headers=auth_headers(token),
        json=profile_data,
    )

    assert response.status_code == 201

    # Second profile
    response = client.post(
        "/profile",
        headers=auth_headers(token),
        json=profile_data,
    )

    assert response.status_code == 409

    assert response.json()["detail"] == "Profile already exists."


def test_update_profile():

    token = create_test_user()

    # Create profile
    client.post(
        "/profile",
        headers=auth_headers(token),
        json={
            "display_name": "Old Name",
            "dob": "2000-01-15",
            "disability_type": "Physical disability",
            "profession": "Student",
            "mobility_type": "Wheelchair",
            "assistive_device": "Powered wheelchair",
            "accessibility_notes": "No stairs.",
            "routine_description": "Morning routine.",
        },
    )

    # Update only selected fields
    response = client.put(
        "/profile",
        headers=auth_headers(token),
        json={
            "display_name": "New Name",
            "profession": "Data Scientist",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["display_name"] == "New Name"
    assert data["profession"] == "Data Scientist"

    # Verify other data wasn't changed
    assert data["mobility_type"] == "Wheelchair"


def test_update_profile_not_found():

    token = create_test_user()

    response = client.put(
        "/profile",
        headers=auth_headers(token),
        json={
            "display_name": "New Name",
        },
    )

    assert response.status_code == 404

    assert response.json()["detail"] == "Profile not found."


def test_delete_profile():

    token = create_test_user()

    # Create profile
    create_response = client.post(
        "/profile",
        headers=auth_headers(token),
        json={
            "display_name": "Test User",
            "dob": "2000-01-15",
            "disability_type": "Physical disability",
            "profession": "Student",
            "mobility_type": "Wheelchair",
            "assistive_device": "Powered wheelchair",
            "accessibility_notes": "No stairs.",
            "routine_description": "Morning routine.",
        },
    )

    assert create_response.status_code == 201

    # Delete
    response = client.delete(
        "/profile",
        headers=auth_headers(token),
    )

    assert response.status_code == 204

    # Verify profile no longer exists
    response = client.get(
        "/profile",
        headers=auth_headers(token),
    )

    assert response.status_code == 404


def test_delete_profile_not_found():

    token = create_test_user()

    response = client.delete(
        "/profile",
        headers=auth_headers(token),
    )

    assert response.status_code == 404

    assert response.json()["detail"] == "Profile not found."


def test_profile_without_authentication():

    response = client.get("/profile")

    assert response.status_code == 401


def test_create_profile_without_authentication():

    response = client.post(
        "/profile",
        json={
            "display_name": "Test User",
            "dob": "2000-01-15",
            "disability_type": "Physical disability",
            "profession": "Student",
            "mobility_type": "Wheelchair",
            "assistive_device": "Powered wheelchair",
            "accessibility_notes": "No stairs.",
            "routine_description": "Morning routine.",
        },
    )

    assert response.status_code == 401