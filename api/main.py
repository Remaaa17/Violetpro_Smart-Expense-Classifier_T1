"""
Smart Expense Classifier API.

Run: python -m uvicorn api.main:app --port 8000      Docs: http://localhost:8000/docs
"""

import json
import time
from contextlib import asynccontextmanager

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, Security
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from fastapi.staticfiles import StaticFiles

from api import config
from api.models import (
    AskRequest, AskResponse, BatchRequest, BatchResponse, Health, MultiResponse, PredictRequest, PredictResponse,
)
from src import usage
from src.llm import MoneyAdvisor
from src.pipeline import MAX_LLM_EXPENSES, MODEL_DIR, ExpenseClassifierPipeline


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pipeline = ExpenseClassifierPipeline(config.GROQ_API_KEY)
    app.state.pipeline.predict("paid for coffee")  # stop here if the models cannot predict
    app.state.advisor = MoneyAdvisor(config.GROQ_API_KEY)
    app.state.started = time.time()
    if not app.state.pipeline.llm.available:
        print("No GROQ_API_KEY: the LLM fallback is off, language models are used instead.")
    yield


app = FastAPI(
    title="Smart Expense Classifier",
    description="Predicts the category of an expense written in Arabic, English or both.",
    version=config.VERSION,
    lifespan=lifespan,
)
app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])


def check_api_key(key: str = Security(APIKeyHeader(name="X-API-Key", auto_error=False))):
    if config.API_KEYS and key not in config.API_KEYS:
        raise HTTPException(401, "Invalid or missing API key. Send it in the X-API-Key header.")


def pipeline(request: Request) -> ExpenseClassifierPipeline:
    return request.app.state.pipeline


@app.exception_handler(HTTPException)
async def http_error(request: Request, error: HTTPException):
    return JSONResponse({"success": False, "error": error.detail}, error.status_code)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, error: RequestValidationError):
    first = error.errors()[0]
    if first["loc"][-1] == "text" and first["type"] == "string_too_short":
        return JSONResponse({"success": False, "error": "Please write what you paid for."}, 422)
    return JSONResponse({"success": False, "error": f"{first['loc'][-1]}: {first['msg']}"}, 422)


# Plain "def" endpoints run in threads, so one slow LLM call does not block other users.
predict_routes = APIRouter(prefix="/api/v1/predict", tags=["Prediction"], dependencies=[Depends(check_api_key)])


@predict_routes.post("", response_model=PredictResponse)
def predict(body: PredictRequest, model=Depends(pipeline)):
    """
    Classify one expense. The language is detected automatically.

    If the text does not say what the money was for, `category` is null: show `message` to the user.
    """
    return {"data": model.predict(body.text, body.use_llm, body.voice)}


@predict_routes.post("/multi", response_model=MultiResponse)
def predict_multi(body: PredictRequest, model=Depends(pipeline)):
    """Find and classify every expense in a sentence. Neighbours with the same category count as one."""
    expenses = model.predict_multi(body.text, body.use_llm, body.voice)
    return {"count": len(expenses), "expenses": expenses}


@predict_routes.post("/batch", response_model=BatchResponse)
def predict_batch(body: BatchRequest, model=Depends(pipeline)):
    """Classify up to 100 separate expenses. With more than 10, the LLMs are not used."""
    ask = body.use_llm and len(body.transactions) <= MAX_LLM_EXPENSES
    results = [{"id": item.id, **model.predict(item.text, ask)} for item in body.transactions]
    return {"count": len(results), "results": results}


app.include_router(predict_routes)


@app.post("/api/v1/ask", response_model=AskResponse, tags=["Money questions"], dependencies=[Depends(check_api_key)])
def ask(body: AskRequest, request: Request):
    """
    Answer a question about the user's money, such as "Can I afford a 900 EGP jacket?", in plain words.

    The app sends only this month's totals and budgets, never the texts of the expenses. Uses gpt-oss-120b,
    counted in /api/v1/usage and stopped by the daily limit like the other LLM calls.
    """
    answer = request.app.state.advisor.ask(body.question, body.facts)
    return {"answer": answer, "status": "answered" if answer else "unavailable"}


@app.get("/health", include_in_schema=False)
@app.get("/api/v1/health", response_model=Health, tags=["Information"])
def health(request: Request, model=Depends(pipeline)):
    return {"status": "healthy", "version": config.VERSION, "llm_available": model.llm.available,
            "uptime_seconds": round(time.time() - request.app.state.started, 1)}


@app.get("/api/v1/usage", tags=["Information"])
def llm_usage():
    """Groq calls per day (UTC) and model since the server started, with the limits left after the last call.

    over_budget counts the calls our daily limit stopped (GROQ_DAILY_LIMIT, 0 means no limit).
    """
    return {"daily_limit_per_model": usage.DAILY_LIMIT, "days": usage.report()}


@app.get("/api/v1/categories", tags=["Information"])
def categories(model=Depends(pipeline)):
    return {"categories": model.model.categories}


@app.get("/api/v1/model", tags=["Information"])
def model_information():
    """Training data and measured accuracy of the model in use."""
    return json.loads((MODEL_DIR / "metadata.json").read_text(encoding="utf-8"))


@app.get("/", include_in_schema=False)
def root():
    return {"name": app.title, "version": config.VERSION, "docs": "/docs", "dashboard": "/dashboard/"}


# The built dashboard (the Docker image builds it; locally use "npm run dev")
if config.DASHBOARD_DIR.is_dir():
    app.mount("/dashboard", StaticFiles(directory=config.DASHBOARD_DIR, html=True), name="dashboard")
