
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from app.clients.scrappa_client import ScrappaClient
from app.core.config import settings
from app.modules.external_properties.controller import router as external_properties_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Validate API key
    if settings.scrappa_api_key is None:
        raise RuntimeError(
            "SCRAPPA_API_KEY is missing in .env file"
        )

    # Create one shared HTTP client
    async with httpx.AsyncClient(
        base_url=settings.scrappa_base_url,
        headers={
            "X-API-KEY": settings.scrappa_api_key.get_secret_value()
        },
        timeout=settings.request_timeout,
        limits=httpx.Limits(
            max_connections=20,
            max_keepalive_connections=10,
        ),
    ) as http_client:

        # Make Scrappa client available to the application
        app.state.scrappa_client = ScrappaClient(http_client)

        yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Multi-platform property and YouTube data aggregator",
    lifespan=lifespan,
)
app.include_router(external_properties_router)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "Property Aggregator API is running",
    }
