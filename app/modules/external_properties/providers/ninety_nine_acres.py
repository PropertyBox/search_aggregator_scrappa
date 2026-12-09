from app.modules.external_properties.providers.base import (
    ProviderResponse,
    extract_items,
)
from app.clients.scrappa_client import ScrappaClient
from app.modules.external_properties.query_resolver import SearchQueryResolver


class NinetyNineAcresService:
    ENDPOINT = "/99acres/v1/search"

    def __init__(self, client: ScrappaClient):
        self.client = client

    async def search(
        self,
        query: str,
        limit: int,
    ) -> ProviderResponse:
        params = SearchQueryResolver.ninety_nine_acres_params(query)

        response = await self.client.get(
            self.ENDPOINT,
            params=params,
        )

        items = extract_items(response, ("properties", "items"))

        return ProviderResponse(items=items[:limit])