from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common import SourceName


class SearchPropertiesRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(min_length=1, max_length=500)

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("query cannot be blank")
        return value


class PropertyPrice(BaseModel):
    amount: float | None = None
    currency: str | None = None
    display: str | None = None


class PropertyLocation(BaseModel):
    city: str | None = None
    locality: str | None = None
    address: str | None = None
    latitude: float | None = None
    longitude: float | None = None


class PropertySpecifications(BaseModel):
    bedrooms: int | None = None
    bathrooms: int | None = None
    area: float | None = None
    area_unit: str | None = None


class PropertyMedia(BaseModel):
    images: list[str] = Field(default_factory=list)
    videos: list[str] = Field(default_factory=list)


class ExternalProperty(BaseModel):
    id: str
    source: SourceName
    source_id: str | None = None
    title: str | None = None
    description: str | None = None
    property_type: str | None = None
    listing_type: str | None = None
    price: PropertyPrice = Field(default_factory=PropertyPrice)
    location: PropertyLocation = Field(default_factory=PropertyLocation)
    specifications: PropertySpecifications = Field(default_factory=PropertySpecifications)
    media: PropertyMedia = Field(default_factory=PropertyMedia)
    posted_at: str | None = None
    listing_url: str | None = None
    contact: dict[str, Any] | str | None = None


class ProviderStatus(BaseModel):
    success: bool
    count: int = 0
    error: str | None = None


class SearchPropertiesData(BaseModel):
    properties: list[ExternalProperty] = Field(default_factory=list)
    sources: dict[str, ProviderStatus]
    total_results: int


class SearchPropertiesResponse(BaseModel):
    success: bool
    message: str
    data: SearchPropertiesData