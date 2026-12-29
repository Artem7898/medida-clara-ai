from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.domain import number
from app.provider import Ollama, local_client
from app.service import DEFAULT_VERSION, MAX_CHARS, Analysis, analyze, invalid_input

ROOT = Path(__file__).parent
templates = Jinja2Templates(directory=ROOT / "templates")
EXAMPLES = {
    "Coinciden": "El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 80 cm.",
    "Diferencia": "El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 75 cm.",
    "Columna": (
        "El techo mide 6,40 m de ancho. La columna está a 5,60 m del borde izquierdo. "
        "Hay un alero de 75 cm."
    ),
}
ROLES = {
    "total": "Ancho total",
    "section": "Tramo",
    "reference": "Referencia",
    "other": "Otra medida",
    "unknown": "Por confirmar",
}
TITLES = {
    "consistent": "Las medidas coinciden",
    "needs_clarification": "Faltan datos por aclarar",
    "unavailable": "No se pudo completar la revisión",
}


def display(value: str | Decimal) -> str:
    return number(Decimal(value)).replace(".", ",")


def title(result: Analysis) -> str:
    decision = result.decision
    if decision.status == "mismatch" and decision.delta_mm:
        delta = Decimal(decision.delta_mm)
        verb = "Faltan" if delta > 0 else "Sobran"
        if abs(delta) == 10:
            verb = "Falta" if delta > 0 else "Sobra"
        return f"{verb} {display(abs(delta) / 10)} cm"
    return TITLES[decision.status]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    async with local_client() as client:
        app.state.provider = Ollama(client)
        yield


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


def render(
    request: Request, text: str = "", result: Analysis | None = None, error: str | None = None
) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "text": text,
            "result": result,
            "error": error,
            "limit": MAX_CHARS,
            "roles": ROLES,
            "examples": EXAMPLES,
            "display": display,
            "heading": title(result) if result else "",
        },
        status_code=422 if error else 503 if result and not result.facts else 200,
        headers={"Cache-Control": "no-store"},
    )


@app.get("/")
async def index(request: Request) -> HTMLResponse:
    return render(request)


@app.post("/analyze")
async def review(request: Request, text: Annotated[str, Form()] = "") -> HTMLResponse:
    if error := invalid_input(text):
        return render(request, text=text, error=error)
    result = await analyze(text, DEFAULT_VERSION, request.app.state.provider)
    return render(request, text, result)
