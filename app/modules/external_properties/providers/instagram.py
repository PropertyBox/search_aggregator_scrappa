from app.clients.scrappa_client import ScrappaClient
from app.modules.external_properties.providers.base import (
    ProviderResponse,
    extract_items,
)

from app.modules.external_properties.query_resolver import SearchQueryResolver


class InstagramService:
    ENDPOINT = "/instagram/search/popular"

    def __init__(self, client: ScrappaClient):
        self.client = client

    async def search(
        self,
        query: str,
        limit: int,
    ) -> ProviderResponse:
        response = await self.client.get(
            self.ENDPOINT,
            params={
                "q":query,
                },
        )
        items = [
                    item 
                    for item in response["media"]
                    if isinstance(item, dict)
                ]
        return ProviderResponse(items=items[:limit])