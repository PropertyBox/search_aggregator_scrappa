from fastapi import APIRouter, Request

from app.core.config import settings
from app.modules.external_properties.dto import (
    SearchPropertiesRequest,
    SearchPropertiesResponse,
)
from app.modules.external_properties.service import (
    ExternalPropertiesService,
    build_providers,
    enabled_provider_names,
)


router = APIRouter(
    prefix="/api/v1/external-properties",
    tags=["external-properties"],
)


@router.post("/search", response_model=SearchPropertiesResponse)
async def search_external_properties(
    body: SearchPropertiesRequest,
    request: Request,
) -> SearchPropertiesResponse:
    service = ExternalPropertiesService(
        providers=build_providers(request.app.state.scrappa_client),
        enabled_providers=enabled_provider_names(settings),
    )
    return await service.search(body)