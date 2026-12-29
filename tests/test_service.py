import asyncio
import json

import httpx
import pytest

from app import service
from app.provider import Ollama
from app.service import Analysis, analyze

TEXT = "Ancho 4 m. Dos tramos de 2 m y 2 m."
GOOD = (
    '{"measurements":[{"4 m":"total"},{"2 m":"section"},{"2 m":"section"}],'
    '"complete_partition":{"Dos tramos":true}}'
)


def exercise(events: list[str | int], text: str = TEXT) -> Analysis:
    calls: list[str] = []

    async def handle(request: httpx.Request) -> httpx.Response:
        data = json.loads(request.content)
        assert data["messages"][1] == {"role": "user", "content": text}
        assert data["messages"][0]["role"] == "system" and "tools" not in data
        calls.append(data["messages"][0]["content"])
        event = events[len(calls) - 1]
        if event == "sleep":
            await asyncio.sleep(1)
        if event == "timeout":
            raise httpx.ReadTimeout("test")
        if event == "connection":
            raise httpx.ConnectError("test")
        if isinstance(event, int):
            return httpx.Response(event)
        return httpx.Response(
            200, json={"message": {"content": event}, "prompt_eval_count": 15, "eval_count": 7}
        )

    async def run() -> Analysis:
        async with httpx.AsyncClient(
            base_url="http://test", transport=httpx.MockTransport(handle)
        ) as client:
            return await analyze(text, "v1", Ollama(client))

    result = asyncio.run(run())
    assert len(calls) == len(events) == len(result.attempts)
    return result


@pytest.mark.parametrize(
    "broken",
    [
        "{",
        GOOD.replace('"4 m"', '"5 m"'),
        GOOD.replace('{"measurements"', '{"extra":0,"measurements"'),
    ],
)
def test_single_repair(broken: str) -> None:
    result = exercise([broken, GOOD])
    assert result.decision.status == "consistent"
    assert result.attempts[-1].repair
    assert sum(a.input_tokens or 0 for a in result.attempts) == 30
    assert exercise([broken, broken]).decision.status == "unavailable"


def test_missing_unit_is_not_a_model_failure() -> None:
    result = exercise([GOOD.replace("4 m", "4")], TEXT.replace("4 m", "4"))
    assert result.decision.reason == "missing_unit"


@pytest.mark.parametrize("error", [400, 401, 403, 404, 500])
def test_permanent(error: int) -> None:
    assert exercise([error]).decision.status == "unavailable"


@pytest.mark.parametrize("error", [429, 503, "timeout", "connection"])
def test_transient(monkeypatch: pytest.MonkeyPatch, error: str | int) -> None:
    monkeypatch.setattr(service, "PAUSE", 0)
    assert exercise([error, GOOD]).decision.status == "consistent"
    assert exercise([error, error]).decision.status == "unavailable"
    assert exercise([error, "{", GOOD]).decision.status == "consistent"


def test_whole_deadline(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(service, "BUDGET", 0.03)
    assert exercise(["sleep"]).attempts[-1].outcome == "deadline"
    assert exercise([503]).decision.status == "unavailable"
