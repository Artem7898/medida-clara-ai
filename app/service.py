import asyncio
from pathlib import Path
from time import monotonic
from typing import Protocol

from pydantic import ValidationError

from app.domain import Decision, Facts, StrictModel, decide
from app.extraction import Version as Version
from app.extraction import extract
from app.provider import ChatResponse, ProviderError
from app.source import SourceError, spans

DEFAULT_VERSION: Version = "v7"
PROMPTS = Path(__file__).parent / "prompts"
MAX_CHARS = 1000
BUDGET = 75.0
PAUSE = 0.3
MAX_CALLS = 3


def prompt_path(version: Version) -> Path:
    # v4 through v7 change only how the response is interpreted.
    return PROMPTS / ("v3.txt" if version in {"v4", "v5", "v6", "v7"} else f"{version}.txt")


class Provider(Protocol):
    async def generate(self, text: str, system: str) -> ChatResponse: ...


class Attempt(StrictModel):
    outcome: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    repair: bool = False
    model_output: str | None = None


class Analysis(StrictModel):
    facts: Facts | None
    decision: Decision
    attempts: list[Attempt]


def invalid_input(text: str) -> str | None:
    if not text.strip():
        return "Escribe o pega el mensaje del cliente."
    if len(text) > MAX_CHARS or len(spans(text)) > 24:
        return f"Usa hasta {MAX_CHARS} caracteres y 24 medidas por mensaje."
    return None


async def analyze(text: str, prompt_version: Version, provider: Provider) -> Analysis:
    if error := invalid_input(text):
        raise ValueError(error)
    deadline = monotonic() + BUDGET
    prompt = prompt_path(prompt_version).read_text(encoding="utf8")
    attempts: list[Attempt] = []
    retried = False
    repair = ""
    for _ in range(MAX_CALLS):
        if monotonic() >= deadline:
            break
        try:
            async with asyncio.timeout(deadline - monotonic()):
                reply = await provider.generate(text, prompt + repair)
        except TimeoutError:
            attempts.append(Attempt(outcome="deadline", repair=bool(repair)))
            break
        except ProviderError as exc:
            attempts.append(Attempt(outcome=exc.kind, repair=bool(repair)))
            if (
                not exc.transient
                or retried
                or len(attempts) >= MAX_CALLS
                or monotonic() + PAUSE >= deadline
            ):
                break
            retried = True
            await asyncio.sleep(PAUSE)
            continue

        attempt = Attempt(
            outcome="ok",
            input_tokens=reply.prompt_eval_count,
            output_tokens=reply.eval_count,
            model_output=reply.message.content,
            repair=bool(repair),
        )
        try:
            facts = extract(
                text,
                reply.message.content,
                version=prompt_version,
            )
        except (ValidationError, SourceError) as exc:
            outcome = "source" if isinstance(exc, SourceError) else "schema"
            attempts.append(attempt.model_copy(update={"outcome": outcome}))
            if repair:
                break
            reason = str(exc) if isinstance(exc, SourceError) else "Respeta el esquema JSON."
            repair = f"\nCorrige la extracción. {reason}"
            continue
        attempts.append(attempt)
        return Analysis(facts=facts, decision=decide(facts), attempts=attempts)
    return Analysis(
        facts=None,
        decision=Decision(status="unavailable", reason="provider_error"),
        attempts=attempts,
    )
