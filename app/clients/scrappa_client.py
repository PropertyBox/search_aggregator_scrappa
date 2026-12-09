
from typing import Any

import httpx


class ScrappaClient:

    def __init__(self, http_client: httpx.AsyncClient):
        self._http_client = http_client

    async def get(
        self,
        endpoint: str,
        params: dict | None = None,
    ) -> Any:

        # Send GET request to Scrappa
        response = await self._http_client.get(
            endpoint.lstrip("/"),
            params=params,
        )

        # Raise an exception for HTTP errors
        response.raise_for_status()

        # Return parsed JSON response
        return response.json()
