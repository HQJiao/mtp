# main.py
from fastapi import FastAPI
from .api.v1.routes import router
from .config.logging_config import setup_logging

app = FastAPI(title="Private LLM Agent Platform")
setup_logging()

app.include_router(router)


@app.get("/")
def health():
    return {"status": "running", "mode": "cpu-only"}
