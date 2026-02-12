# main.py
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI
from api.v1.routes import router
from config.logging_config import setup_logging

app = FastAPI(title="Private LLM Agent Platform")
setup_logging()

app.include_router(router)


@app.get("/")
def health():
    return {"status": "running", "mode": "cpu-only"}