from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .api.catalog import router as catalog_router

app = FastAPI(title="Jara Market API")
app.include_router(catalog_router)

# Serve the website from the same address as the API, so the browser needs no special permissions.
FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")
