
import re

from app.clients.scrappa_client import ScrappaClient
from app.modules.external_properties.providers.base import ProviderResponse


class TelegramService:
    ENDPOINT = "/telegram/channels/{username}/posts"

    def __init__(self, client: ScrappaClient):
        self.client = client

    async def search(
        self,
        query: str,
        limit: int,
    ) -> ProviderResponse:

        username = "properties in hyderabad"

        # Remove all spaces from channel username
        username = re.sub(r"\s+", "", username.strip())

        endpoint = self.ENDPOINT.format(
            username=username
        )

        response = await self.client.get(endpoint)

        posts = response.get("data", {}).get("posts", [])

        return ProviderResponse(
            items=[
                item for item in posts
                if isinstance(item, dict)
            ][:limit]
        )
