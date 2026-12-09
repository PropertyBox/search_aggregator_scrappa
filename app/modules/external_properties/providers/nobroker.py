from app.modules.external_properties.providers.base import (
    ProviderResponse,
    extract_items,
)
from app.clients.scrappa_client import ScrappaClient
from app.modules.external_properties.query_resolver import SearchQueryResolver


class NoBrokerService:
    ENDPOINT = "/nobroker/search"

    def __init__(self, client: ScrappaClient):
        self.client = client

    async def search(
        self,
        query: str,
        limit: int,
    ) -> ProviderResponse:
        response = await self.client.get(
            self.ENDPOINT,
            params=SearchQueryResolver.nobroker_params(query),
        )
        items = extract_items(response, ("listings", "items", "properties"))
        return ProviderResponse(items=items[:limit])