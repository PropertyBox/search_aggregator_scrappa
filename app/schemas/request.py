
from pydantic import BaseModel, Field, model_validator

from app.schemas.common import ListingType, PropertyType


class SearchRequest(BaseModel):

    # Location filters
    city: str = Field(
        min_length=2,
        max_length=100,
        description="City name, e.g. Dehradun"
    )

    locality: str | None = Field(
        default=None,
        max_length=150,
        description="Locality name, e.g. Dalanwala"
    )

    # Property filters
    listing_type: ListingType

    property_type: PropertyType | None = None

    bedrooms: int | None = Field(
        default=None,
        ge=1,
        le=20
    )

    # Price filters
    min_price: float | None = Field(
        default=None,
        ge=0
    )

    max_price: float | None = Field(
        default=None,
        ge=0
    )

    # Global pagination
    page: int = Field(
        default=1,
        ge=1
    )

    limit: int = Field(
        default=20,
        ge=1,
        le=100
    )

    @model_validator(mode="after")
    def validate_price_range(self):

        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError(
                "min_price cannot be greater than max_price"
            )

        return self
