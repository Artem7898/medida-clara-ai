"""Prepare a local model before serving the first form."""

import json
import os

import httpx

from app.provider import OPTIONS


def download(client: httpx.Client, model: str) -> None:
    print(f"Descargando {model}. El primer inicio puede tardar varios minutos.")
    last = -1
    with client.stream("POST", "/api/pull", json={"model": model}) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            event = json.loads(line)
            if event.get("status") == "success":
                return
            total = event.get("total", 0)
            if total >= 1_000_000:
                progress = event.get("completed", 0) * 10 // total
                if progress > last:
                    print(f"Descarga de pesos: {progress * 10}%")
                    last = progress
    raise SystemExit("Ollama no confirmó la descarga. Vuelve a ejecutar make up.")


def prepare(client: httpx.Client, model: str) -> None:
    response = client.post("/api/show", json={"model": model})
    if response.status_code == 404:
        download(client, model)
    else:
        response.raise_for_status()

    print(f"Cargando {model} en memoria…")
    client.post(
        "/api/generate",
        json={"model": model, "keep_alive": "30m", "stream": False, "options": OPTIONS},
    ).raise_for_status()
    print("Modelo listo.")


if __name__ == "__main__":
    try:
        with httpx.Client(base_url=os.environ["OLLAMA_URL"], timeout=180, trust_env=False) as api:
            prepare(api, os.environ["MODEL"])
    except (httpx.HTTPError, ValueError) as exc:
        raise SystemExit(
            "No se pudo preparar el modelo. Revisa la conexión y el nombre del modelo. "
            "Consulta docker compose logs ollama y vuelve a ejecutar make up."
        ) from exc
