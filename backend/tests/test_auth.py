import pytest
from httpx import AsyncClient

from app.models.user import User


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_register_and_login(client: AsyncClient) -> None:
    register = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "newuser@test.com",
            "password": "password123",
            "full_name": "New User",
        },
    )
    assert register.status_code == 201
    assert register.json()["email"] == "newuser@test.com"

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "newuser@test.com", "password": "password123"},
    )
    assert login.status_code == 200
    assert "access_token" in login.json()
    assert "refresh_token" in login.json()


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient) -> None:
    await client.post(
        "/api/v1/auth/register",
        json={"email": "refresh@test.com", "password": "password123"},
    )
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "refresh@test.com", "password": "password123"},
    )
    refresh = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": login.json()["refresh_token"]},
    )
    assert refresh.status_code == 200
    assert "access_token" in refresh.json()


@pytest.mark.asyncio
async def test_forgot_and_reset_password(
    client: AsyncClient, session_factory
) -> None:
    await client.post(
        "/api/v1/auth/register",
        json={"email": "reset@test.com", "password": "password123"},
    )
    forgot = await client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "reset@test.com"},
    )
    assert forgot.status_code == 200

    from sqlalchemy import select

    async with session_factory() as session:
        result = await session.execute(
            select(User).where(User.email == "reset@test.com")
        )
        user = result.scalar_one()
        token = user.password_reset_token
        assert token is not None

    reset = await client.post(
        "/api/v1/auth/reset-password",
        json={"token": token, "password": "newpassword123"},
    )
    assert reset.status_code == 200

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "reset@test.com", "password": "newpassword123"},
    )
    assert login.status_code == 200


@pytest.mark.asyncio
async def test_verify_email(client: AsyncClient, session_factory) -> None:
    register = await client.post(
        "/api/v1/auth/register",
        json={"email": "verify@test.com", "password": "password123"},
    )
    assert register.json()["email_verified"] is False

    from sqlalchemy import select

    async with session_factory() as session:
        result = await session.execute(
            select(User).where(User.email == "verify@test.com")
        )
        user = result.scalar_one()
        token = user.email_verification_token

    verify = await client.post(
        "/api/v1/auth/verify-email",
        json={"token": token},
    )
    assert verify.status_code == 200
    assert verify.json()["email_verified"] is True
