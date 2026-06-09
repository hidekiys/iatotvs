import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.routers import analise

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="IA TOTVS - Análise de Reuniões", version="1.0.0")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    body = await request.body()
    logger.error(f"[422] Erros de validação: {exc.errors()}")
    logger.error(f"[422] Body recebido (primeiros 500 chars): {body[:500].decode('utf-8', errors='replace')}")
    return JSONResponse(status_code=422, content={"detail": exc.errors()})


app.include_router(analise.router)


@app.get("/health")
def health():
    return {"status": "ok"}
