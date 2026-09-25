from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_register_user():
    response = client.post(
        "/auth/register",
        json={
            "email": "testuser@example.com",
            "password": "TestPassword123",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"

    assert "user" in data
    assert data["user"]["email"] == "testuser@example.com"
    assert data["user"]["is_active"] is True


def test_register_duplicate_user():
    email = "duplicate@example.com"

    # First registration
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "TestPassword123",
        },
    )

    assert response.status_code == 201

    # Second registration with same email
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "TestPassword123",
        },
    )

    assert response.status_code == 409

    assert response.json()["detail"] == "Email is already registered."


def test_login_success():
    email = "loginuser@example.com"
    password = "TestPassword123"

    # Register
    register_response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert register_response.status_code == 201

    # Login
    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == email


def test_login_wrong_password():
    email = "wrongpassword@example.com"

    # Register
    client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "CorrectPassword123",
        },
    )

    # Login with wrong password
    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "WrongPassword123",
        },
    )

    assert response.status_code == 401

    assert response.json()["detail"] == "Invalid email or password."


def test_login_nonexistent_user():
    response = client.post(
        "/auth/login",
        json={
            "email": "doesnotexist@example.com",
            "password": "TestPassword123",
        },
    )

    assert response.status_code == 401

    assert response.json()["detail"] == "Invalid email or password."


def test_get_current_user():
    email = "currentuser@example.com"
    password = "TestPassword123"

    # Register
    register_response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert register_response.status_code == 201

    token = register_response.json()["access_token"]

    # Access protected endpoint
    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["email"] == email
    assert data["is_active"] is True


def test_get_current_user_without_token():
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_get_current_user_with_invalid_token():
    response = client.get(
        "/auth/me",
        headers={
            "Authorization": "Bearer invalid-token"
        },
    )

    assert response.status_code == 401


def test_register_invalid_email():
    response = client.post(
        "/auth/register",
        json={
            "email": "not-an-email",
            "password": "TestPassword123",
        },
    )

    assert response.status_code == 422


def test_register_short_password():
    response = client.post(
        "/auth/register",
        json={
            "email": "shortpassword@example.com",
            "password": "123",
        },
    )

    assert response.status_code == 422