"""One local Ollama request per call. Transport retries are disabled."""

import os
from dataclasses import dataclass

import httpx
from pydantic import BaseModel, ValidationError

from app.extraction import schema_for

DEFAULT_MODEL = "qwen2.5:0.5b"
MODEL = os.getenv("MODEL", DEFAULT_MODEL)
URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
OPTIONS = {"temperature": 0, "seed": 17, "num_ctx": 2048, "num_thread": 3, "num_predict": 512}
CONNECT = 3.0
READ = 45.0


class ChatMessage(BaseModel):
    content: str


class ChatResponse(BaseModel):
    message: ChatMessage
    prompt_eval_count: int | None = None
    eval_count: int | None = None


@dataclass
class ProviderError(Exception):
    kind: str
    transient: bool = False


class Ollama:
    def __init__(self, client: httpx.AsyncClient, model: str = MODEL) -> None:
        self.model = model
        self.client = client

    async def generate(self, text: str, system: str) -> ChatResponse:
        try:
            response = await self.client.post(
                "/api/chat",
                json={
                    "model": self.model,
                    "stream": False,
                    "keep_alive": "30m",
                    "options": OPTIONS,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": text},
                    ],
                    "format": schema_for(text),
                },
            )
            response.raise_for_status()
            return ChatResponse.model_validate_json(response.content)
        except httpx.HTTPStatusError as exc:
            code = exc.response.status_code
            raise ProviderError(f"http_{code}", code in {429, 503}) from exc
        except httpx.TimeoutException as exc:
            raise ProviderError("timeout", True) from exc
        except (httpx.NetworkError, httpx.RemoteProtocolError) as exc:
            raise ProviderError("connection", True) from exc
        except (httpx.HTTPError, ValidationError) as exc:
            raise ProviderError("protocol") from exc


def local_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        base_url=URL,
        timeout=httpx.Timeout(READ, connect=CONNECT),
        trust_env=False,
        transport=httpx.AsyncHTTPTransport(retries=0, trust_env=False),
    )
