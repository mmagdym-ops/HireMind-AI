import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_and_list_companies(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    create = await client.post(
        "/api/v1/companies",
        json={"name": "Acme Corp", "industry": "Technology"},
        headers=auth_headers,
    )
    assert create.status_code == 201
    company = create.json()
    assert company["name"] == "Acme Corp"
    assert company["slug"] == "acme-corp"

    listing = await client.get("/api/v1/companies", headers=auth_headers)
    assert listing.status_code == 200
    assert listing.json()["total"] >= 1


@pytest.mark.asyncio
async def test_create_candidate(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    response = await client.post(
        "/api/v1/candidates",
        json={
            "email": "candidate@test.com",
            "full_name": "Jane Candidate",
            "location": "Remote",
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["full_name"] == "Jane Candidate"


@pytest.mark.asyncio
async def test_create_job_and_application(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    company = await client.post(
        "/api/v1/companies",
        json={"name": "Hiring Inc"},
        headers=auth_headers,
    )
    company_id = company.json()["id"]

    job = await client.post(
        "/api/v1/jobs",
        json={
            "company_id": company_id,
            "title": "Backend Engineer",
            "description": "Build APIs",
            "status": "open",
        },
        headers=auth_headers,
    )
    assert job.status_code == 201

    candidate = await client.post(
        "/api/v1/candidates",
        json={"email": "applicant@test.com", "full_name": "Applicant"},
        headers=auth_headers,
    )

    application = await client.post(
        "/api/v1/applications",
        json={
            "candidate_id": candidate.json()["id"],
            "job_id": job.json()["id"],
        },
        headers=auth_headers,
    )
    assert application.status_code == 201
    assert application.json()["status"] == "submitted"


@pytest.mark.asyncio
async def test_viewer_cannot_create_company(
    client: AsyncClient, viewer_user
) -> None:
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": viewer_user.email, "password": "password123"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    response = await client.post(
        "/api/v1/companies",
        json={"name": "Forbidden Corp"},
        headers=headers,
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_skill(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    response = await client.post(
        "/api/v1/skills",
        json={"name": "Python", "category": "Programming"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["name"] == "python"
