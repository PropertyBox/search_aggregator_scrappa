
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, HttpUrl

from app.schemas.common import (
    ListingType,
    PropertyType,
    SourceName,
)


class Property(BaseModel):

    # Unique property identity
    id: str = Field(
        description="Unique ID with source prefix, e.g. magicbricks:12345"
    )

    source: SourceName

    # Basic property information
    title: str

    price: Decimal | None = None

    currency: str = "INR"

    # Location information
    city: str
    locality: str | None = None
    address: str | None = None

    # Property details
    listing_type: ListingType
    property_type: PropertyType | None = None

    bedrooms: int | None = Field(
        default=None,
        ge=0
    )

    bathrooms: int | None = Field(
        default=None,
        ge=0
    )

    area_value: Decimal | None = None
    area_unit: str | None = None

    # Images and original listing
    image_url: HttpUrl | None = None
    original_url: HttpUrl

    # Listing freshness and tracking
    listed_at: datetime
    fetched_at: datetime
