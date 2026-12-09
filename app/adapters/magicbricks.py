
from typing import Any

from app.clients.scrappa_client import ScrappaClient
from app.schemas.common import ListingType, PropertyType
from app.schemas.request import SearchRequest


class MagicBricksAdapter:

    SEARCH_ENDPOINT = "/magicbricks/v1/search"
    DETAIL_ENDPOINT = "/magicbricks/v1/listing"

    PROPERTY_TYPE_MAP = {
        PropertyType.APARTMENT: "flat",
        PropertyType.INDEPENDENT_HOUSE: "house",
        PropertyType.VILLA: "villa",
        PropertyType.PLOT: "plot",
    }

    def __init__(self, client: ScrappaClient):
        self.client = client

    async def search(
        self,
        request: SearchRequest,
        page: int = 1,
        limit: int = 150,
    ) -> list[dict[str, Any]]:

        if request.property_type is None:
            raise ValueError(
                "MagicBricks requires a property type."
            )

        if request.listing_type == ListingType.PG:
            raise ValueError(
                "MagicBricks adapter does not support PG searches."
            )

        property_type = self.PROPERTY_TYPE_MAP.get(
            request.property_type
        )

        if property_type is None:
            raise ValueError(
                "Unsupported MagicBricks property type."
            )

        category = (
            "buy"
            if request.listing_type == ListingType.SALE
            else "rent"
        )

        params = {
            "city": request.city,
            "category": category,
            "property_type": property_type,
            "page": page,
            "limit": min(limit, 150),
        }

        response = await self.client.get(
            self.SEARCH_ENDPOINT,
            params=params,
        )

        if not response.get("success"):
            raise RuntimeError(
                "MagicBricks search request failed."
            )

        data = response.get("data", {})

        return data.get("items", [])

    async def get_listing_detail(
        self,
        listing_id: str,
    ) -> dict[str, Any]:

        response = await self.client.get(
            self.DETAIL_ENDPOINT,
            params={"id": listing_id},
        )

        if not response.get("success"):
            raise RuntimeError(
                f"MagicBricks detail request failed: {listing_id}"
            )

        return response.get("data", {})
