
import asyncio
import json

import httpx

from app.clients.scrappa_client import ScrappaClient
from app.core.config import settings


async def main():

    if settings.scrappa_api_key is None:
        raise RuntimeError("SCRAPPA_API_KEY is missing")

    async with httpx.AsyncClient(
        base_url=settings.scrappa_base_url,
        headers={
            "X-API-KEY": settings.scrappa_api_key.get_secret_value()
        },
        timeout=settings.request_timeout,
    ) as http_client:

        scrappa = ScrappaClient(http_client)

        response = await scrappa.get(
            "/magicbricks/v1/listing",
            params={
                "id": "86933599"
            },
        )

        print(
            json.dumps(
                response,
                indent=4,
                ensure_ascii=False,
            )
        )


if __name__ == "__main__":
    asyncio.run(main())
