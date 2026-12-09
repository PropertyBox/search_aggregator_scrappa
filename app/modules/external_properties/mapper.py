import hashlib
import json
import re
from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from app.modules.external_properties.dto import (
    ExternalProperty,
    PropertyLocation,
    PropertyMedia,
    PropertyPrice,
    PropertySpecifications,
)
from app.schemas.common import SourceName


def _first(data: Mapping[str, Any], *keys: str) -> Any:
    for key in keys:
        value = data.get(key)
        if value is not None and value != "":
            return value
    return None


def _mapping(value: Any) -> Mapping[str, Any]:
    return value if isinstance(value, Mapping) else {}


def _string(value: Any) -> str | None:
    if value is None or value == "":
        return None
    if isinstance(value, (str, int, float, Decimal)):
        return str(value)
    return None


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None

    if isinstance(value, Mapping):
        value = _first(value, "amount", "value", "area", "size", "price")

    if isinstance(value, (int, float, Decimal)):
        return float(value)

    if isinstance(value, str):
        match = re.fullmatch(r"\s*(-?\d+(?:,\d{3})*(?:\.\d+)?)\s*", value)
        if match:
            try:
                return float(Decimal(match.group(1).replace(",", "")))
            except InvalidOperation:
                return None

    return None


def _display_number(value: Any) -> float | None:
    text = _string(value)
    if text is None:
        return None

    match = re.search(r"-?\d+(?:,\d{3})*(?:\.\d+)?", text)
    if not match:
        return None

    try:
        return float(Decimal(match.group().replace(",", "")))
    except InvalidOperation:
        return None


def _property_type(value: Any) -> str | None:
    text = _string(value)
    if text is None:
        return None

    normalized = text.casefold().replace("-", "_").replace(" ", "_")
    if "apartment" in normalized or "flat" in normalized:
        return "apartment"
    if "villa" in normalized:
        return "villa"
    if "plot" in normalized or "land" in normalized:
        return "plot"
    if "commercial" in normalized:
        return "commercial"
    if "house" in normalized or "independent" in normalized:
        return "independent_house"

    return None


def _listing_type(value: Any) -> str | None:
    text = _string(value)
    if text is None:
        return None

    normalized = text.casefold()
    if normalized in {"sale", "sell", "buy", "for sale", "resale"}:
        return "sale"
    if normalized in {"rent", "rental", "lease", "for rent"}:
        return "rent"
    if normalized == "pg" or "paying guest" in normalized:
        return "pg"

    return None


def _urls(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value] if value else []
    if not isinstance(value, list):
        return []

    urls = []
    for item in value:
        url = _string(item)
        if url is None and isinstance(item, Mapping):
            url = _string(_first(item, "url", "src", "image_url", "video_url"))
        if url:
            urls.append(url)
    return urls


def _bedroom_count(value: Any) -> int | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return int(value)
    if isinstance(value, str):
        match = re.search(r"\d+", value)
        if match:
            return int(match.group())
    return None


def _contact(value: Any) -> dict[str, Any] | str | None:
    if isinstance(value, str):
        return value
    if not isinstance(value, Mapping):
        return None

    allowed = (
        "name",
        "phone",
        "email",
        "url",
        "channel_name",
        "channel_url",
        "agency_name",
    )
    contact = {key: value[key] for key in allowed if value.get(key) is not None}
    return contact or None


def normalize_property(raw: Mapping[str, Any], source: SourceName) -> ExternalProperty:
    raw = _mapping(raw)
    raw_location = _mapping(_first(raw, "location", "address_details"))
    raw_price = _mapping(raw.get("price"))
    raw_area = _first(raw, "area", "carpet_area", "covered_area", "built_up_area")
    raw_area_mapping = _mapping(raw_area)
    specifications = _mapping(_first(raw, "specifications", "features"))
    media_data = _mapping(raw.get("media"))

    source_id = _string(_first(raw, "id", "listing_id", "property_id", "video_id", "videoId"))
    listing_url = _string(_first(raw, "listing_url", "url", "video_url", "videoUrl", "link","permalink"))
    if source == SourceName.YOUTUBE and not listing_url and source_id:
        listing_url = f"https://www.youtube.com/watch?v={source_id}"

    if source_id:
        property_id = f"{source.value}:{source_id}"
    else:
        identity = listing_url or json.dumps(raw, sort_keys=True, default=str)
        digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:16]
        property_id = f"{source.value}:{digest}"

    images = _urls(_first(media_data, "images") or _first(raw, "images", "image_urls"))
    image = _string(_first(raw, "image", "image_url", "thumbnail", "thumbnail_url"))
    if image and image not in images:
        images.append(image)

    videos = _urls(_first(media_data, "videos") or raw.get("videos"))
    if source == SourceName.YOUTUBE and listing_url and listing_url not in videos:
        videos.append(listing_url)

    currency = _string(_first(raw_price, "currency") or _first(raw, "currency"))
    amount_value = _first(raw_price, "amount", "value", "price")
    if amount_value is None:
        amount_value = raw.get("price")
    amount = _number(amount_value)
    display = _string(
        _first(raw_price, "display", "price_display", "display_value")
        or _first(raw, "price_display", "price_text")
    )
    
    

    area_value = _number(raw_area)
    if area_value is None:
        area_value = _display_number(_first(raw_area_mapping, "display", "formatted"))
    area_unit = _string(
        _first(raw_area_mapping, "unit", "area_unit")
        or _first(raw, "area_unit", "unit")
    )
    if area_unit:
        area_unit = area_unit.casefold().replace("sq. ft.", "sqft").replace("sq.ft.", "sqft").replace("sq.ft", "sqft")

    channel = _mapping(raw.get("channel"))
    contact = _contact(_first(raw, "contact", "owner", "seller", "agent"))
    if source == SourceName.YOUTUBE and channel:
        contact = _contact(
            {
                "channel_name": _first(channel, "name", "title"),
                "channel_url": _first(channel, "url", "link"),
            }
        )

    address_value = _first(raw_location, "address", "full_address", "formatted_address")
    if address_value is None:
        address_value = _first(raw, "address", "full_address")

    return ExternalProperty(
        id=property_id,
        source=source,
        source_id=source_id,
        title=_string(_first(raw, "title", "name", "heading")),
        description=_string(_first(raw, "description", "summary")),
        property_type=_property_type(_first(raw, "property_type", "propertyType", "type")),
        listing_type=_listing_type(_first(raw, "listing_type", "transaction_type", "category")),
        price=PropertyPrice(amount=amount, currency=currency, display=display),
        location=PropertyLocation(
            city=_string(_first(raw_location, "city") or _first(raw, "city")),
            locality=_string(_first(raw_location, "locality", "area", "neighborhood") or _first(raw, "locality", "neighborhood")),
            address=_string(address_value),
            latitude=_number(
                _first(raw_location, "latitude", "lat")
                if _first(raw_location, "latitude", "lat") is not None
                else _first(raw, "latitude", "lat")
            ),
            longitude=_number(
                _first(raw_location, "longitude", "lon", "lng")
                if _first(raw_location, "longitude", "lon", "lng") is not None
                else _first(raw, "longitude", "lon", "lng")
            ),
        ),
        specifications=PropertySpecifications(
            bedrooms=_bedroom_count(_first(specifications, "bedrooms", "bhk") or _first(raw, "bedrooms", "bhk", "bhk_config")),
            bathrooms=_bedroom_count(_first(specifications, "bathrooms") or raw.get("bathrooms")),
            area=area_value,
            area_unit=area_unit,
        ),
        media=PropertyMedia(images=images, videos=videos),
        posted_at=_string(_first(raw, "posted_at", "postedAt", "published_at", "publishedTime", "listed_at")),
        listing_url=listing_url,
        contact=contact,
    )


def canonical_url(value: str | None) -> str | None:
    if not value:
        return None

    parsed = urlsplit(value.strip())
    if not parsed.scheme or not parsed.netloc:
        return value.strip().rstrip("/")

    path = parsed.path.rstrip("/")
    return urlunsplit((parsed.scheme.casefold(), parsed.netloc.casefold(), path, parsed.query, ""))