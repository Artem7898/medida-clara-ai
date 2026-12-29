import asyncio
import json

import httpx

from app.provider import ChatMessage, ChatResponse, ProviderError
from app.web import app
from tests.test_service import GOOD, TEXT


class Fixture:
    def __init__(self) -> None:
        self.calls = 0

    async def generate(self, text: str, system: str) -> ChatResponse:
        self.calls += 1
        if "error" in text:
            raise ProviderError("private-error")
        return ChatResponse(message=ChatMessage(content=GOOD))


def test_form() -> None:
    asyncio.run(_exercise())


async def _exercise() -> None:
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        fixture = Fixture()
        app.state.provider = fixture
        page = await client.get("/")
        assert page.status_code == 200 and 'label for="text"' in page.text
        for text in ("   ", "a" * 1001, "1 m " * 25):
            assert (await client.post("/analyze", data={"text": text})).status_code == 422
        assert fixture.calls == 0
        text = TEXT + "<script>alert('x')</script>"
        response = await client.post("/analyze", data={"text": text})
        assert response.status_code == 200
        assert "Las medidas coinciden" in response.text and "4000 mm" in response.text
        assert "&lt;script&gt;" in response.text and "<script>alert" not in response.text
        assert json.dumps({"measurements": []}) not in response.text
        failure = await client.post("/analyze", data={"text": "error del proveedor"})
        assert failure.status_code == 503
        assert "error del proveedor" in failure.text and "vuelve a pulsar" in failure.text
        assert "private-error" not in failure.text and fixture.calls == 2
