from app.clients.scrappa_client import ScrappaClient
from app.modules.external_properties.providers.base import (
    ProviderResponse,
    extract_items,
)

from app.modules.external_properties.query_resolver import SearchQueryResolver


class MagicBricksService:
    ENDPOINT = "/magicbricks/v1/search"

    def __init__(self, client: ScrappaClient):
        self.client = client

    async def search(
        self,
        query: str,
        limit: int,
    ) -> ProviderResponse:
        response = await self.client.get(
            self.ENDPOINT,
            params=SearchQueryResolver.magicbricks_params(query),
        )
        items = extract_items(response, ("items", "properties"))
        return ProviderResponse(items=items[:limit])