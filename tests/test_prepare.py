import json

import httpx
import pytest

from app.prepare import prepare


@pytest.mark.parametrize("installed", [True, False])
def test_prepare_downloads_only_once(installed: bool) -> None:
    calls: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        assert json.loads(request.content)["model"] == "test:local"
        if request.url.path == "/api/show":
            return httpx.Response(200 if installed else 404)
        if request.url.path == "/api/pull":
            return httpx.Response(
                200, text='{"total":1000000,"completed":500000}\n{"status":"success"}\n'
            )
        return httpx.Response(200)

    with httpx.Client(base_url="http://ollama", transport=httpx.MockTransport(handle)) as api:
        prepare(api, "test:local")
    expected = ["/api/show", "/api/generate"]
    if not installed:
        expected.insert(1, "/api/pull")
    assert calls == expected


def test_interrupted_download_stops_startup() -> None:
    def handle(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/show":
            return httpx.Response(404)
        assert request.url.path == "/api/pull"
        return httpx.Response(200, text='{"error":"gone"}\n')

    with httpx.Client(base_url="http://ollama", transport=httpx.MockTransport(handle)) as api:
        with pytest.raises(SystemExit, match="descarga"):
            prepare(api, "test:local")
