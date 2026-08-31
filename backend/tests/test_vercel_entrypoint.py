import pytest
from httpx import ASGITransport, AsyncClient

from api.index import app


@pytest.mark.asyncio
async def test_vercel_entrypoint_routes_requests_to_shop_app():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
