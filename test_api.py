import pytest
from httpx import ASGITransport, AsyncClient

from main import app

TENANT_HEADER = "X-Tenant-ID"


@pytest.fixture
def client():
    from main import store

    store.tenants.clear()
    store.cases.clear()
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


@pytest.mark.asyncio
async def test_tenant_a_and_rule(client):
    """2 calls AND 1 document."""
    r = await client.post("/tenants", json={"name": "Tenant A"})
    tenant_id = r.json()["id"]

    await client.put(
        f"/tenants/{tenant_id}/readiness-rules",
        json={
            "operator": "and",
            "conditions": [
                {"artifact_type": "call", "min_count": 2},
                {"artifact_type": "document", "min_count": 1},
            ],
        },
    )
    await client.put(
        f"/tenants/{tenant_id}/webhook",
        json={"url": "https://example.com/hook"},
    )

    headers = {TENANT_HEADER: tenant_id}
    case = (await client.post("/cases", json={}, headers=headers)).json()

    r = await client.post(
        f"/cases/{case['id']}/artifacts",
        json={"artifact_type": "call"},
        headers=headers,
    )
    assert r.json()["case_ready"] is False

    await client.post(
        f"/cases/{case['id']}/artifacts",
        json={"artifact_type": "call"},
        headers=headers,
    )
    r = await client.post(
        f"/cases/{case['id']}/artifacts",
        json={"artifact_type": "document"},
        headers=headers,
    )
    assert r.json()["case_ready"] is True


@pytest.mark.asyncio
async def test_tenant_b_or_rule(client):
    """1 call OR 2 emails."""
    r = await client.post("/tenants", json={"name": "Tenant B"})
    tenant_id = r.json()["id"]

    await client.put(
        f"/tenants/{tenant_id}/readiness-rules",
        json={
            "operator": "or",
            "conditions": [
                {"artifact_type": "call", "min_count": 1},
                {"artifact_type": "email", "min_count": 2},
            ],
        },
    )

    headers = {TENANT_HEADER: tenant_id}
    case = (await client.post("/cases", json={}, headers=headers)).json()

    r = await client.post(
        f"/cases/{case['id']}/artifacts",
        json={"artifact_type": "call"},
        headers=headers,
    )
    assert r.json()["case_ready"] is True
