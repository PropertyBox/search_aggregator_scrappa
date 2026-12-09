from typing import Any

from app.clients.scrappa_client import ScrappaClient
from app.modules.external_properties.providers.base import ProviderResponse


class YouTubeService:
    ENDPOINT = "/youtube/search"

    def __init__(self, client: ScrappaClient):
        self.client = client

    async def search(
        self,
        query: str,
        limit: int,
    ) -> ProviderResponse:
        response: Any = await self.client.get(
            self.ENDPOINT,
            params={
                "query": query,
                "limit": limit,
                "type": "video",
                "gl": "IN",
                "hl": "en",
            },
        )
        if not isinstance(response, dict) or not isinstance(response.get("results"), list):
            raise RuntimeError("Invalid YouTube response")

        items = [
            item
            for item in response["results"]
            if isinstance(item, dict)
            and str(item.get("type") or "").casefold() == "video"
        ]
        return ProviderResponse(items=items[:limit])