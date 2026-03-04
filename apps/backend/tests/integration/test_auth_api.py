import pytest
from app.models.user import User, UserRole
from app.utils.security import hash_password


@pytest.mark.asyncio
class TestAuthAPI:
    async def test_register(self, client):
        resp = await client.post("/api/auth/register", json={
            "name": "New User",
            "email": "newuser@example.com",
            "password": "securepassword123",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["email"] == "newuser@example.com"

    async def test_login(self, client, db_session):
        # Insert a user
        user = User(
            name="Login User",
            email="login@example.com",
            password_hash=hash_password("testpass123"),
            role=UserRole.MEMBER,
        )
        db_session.add(user)
        await db_session.commit()

        resp = await client.post("/api/auth/login", json={
            "email": "login@example.com",
            "password": "testpass123",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
