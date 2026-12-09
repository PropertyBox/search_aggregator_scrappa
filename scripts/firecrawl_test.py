
import asyncio
import json

import httpx

from app.core.config import settings


async def main():

    if settings.firecrawl_api_key is None:
        raise RuntimeError("FIRECRAWL_API_KEY is missing")

    async with httpx.AsyncClient(
        base_url="https://api.firecrawl.dev",
        headers={
            "Authorization": (
                f"Bearer {settings.firecrawl_api_key.get_secret_value()}"
            ),
            "Content-Type": "application/json",
        },
        timeout=settings.request_timeout,
    ) as http_client:

        print("\nSending request to Firecrawl...")

        response = await http_client.post(
    "/v2/search",
    json={
        "query": "2 BHK flat tour Nizampet Hyderabad site:youtube.com",
        "limit": 40,
        "sources": ["web"],
        "country": "IN",
        "includeDomains": ["youtube.com"],
        "tbs": "qdr:m",
    },
)

        response.raise_for_status()

        data = response.json()

        print("\n========== API RESPONSE ==========")

        print("Response type:", type(data))

        results = data.get("data", {}).get("web", [])

        videos = []

        for item in results:

            video = {
                "title": item.get("title"),
                "video_url": item.get("url"),
                "description": item.get("description"),
            }

            videos.append(video)

        print(f"\nTotal results found: {len(videos)}")

        for video in videos:
            print(
                json.dumps(
                    video,
                    indent=4,
                    ensure_ascii=False,
                )
            )

        print("\nFull response:")

        print(
            json.dumps(
                data,
                indent=4,
                ensure_ascii=False,
                default=str,
            )
        )

        print("\n========== END RESPONSE ==========")


if __name__ == "__main__":
    asyncio.run(main())
