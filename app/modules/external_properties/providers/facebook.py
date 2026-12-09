from app.clients.scrappa_client import ScrappaClient
from app.modules.external_properties.providers.base import (
    ProviderResponse,
    extract_items,
)

from app.modules.external_properties.query_resolver import SearchQueryResolver


class FacebookService:
    ENDPOINT = "/facebook/marketplace/search"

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
                "query": query,
                "max_age_days": 30,
                "sort_by":"newest"
                
                },
        )
        items = [
            item 
            for item in response["listings"]
            if isinstance(item, dict)
        ]
        return ProviderResponse(items=items[:limit])