import re
from dataclasses import dataclass

from app.adapters.magicbricks import MagicBricksAdapter
from app.modules.external_properties.providers.base import ProviderUnavailableError
from app.schemas.common import PropertyType


class QueryResolutionError(ProviderUnavailableError):
    pass


@dataclass(frozen=True)
class _City:
    name: str
    aliases: tuple[str, ...]
    nobroker_value: str | None = None


@dataclass(frozen=True)
class _ResolvedCity:
    city: _City
    query_value: str


_CITIES = (
    _City("Greater Noida", ("Greater Noida", "greater_noida"), "greater_noida"),
    _City("Bengaluru", ("Bengaluru", "Bangalore"), "bangalore"),
    _City("Gurugram", ("Gurugram", "Gurgaon"), "gurgaon"),
    _City("Delhi", ("New Delhi", "Delhi"), "delhi"),
    _City("Mumbai", ("Mumbai",), "mumbai"),
    _City("Pune", ("Pune",), "pune"),
    _City("Chennai", ("Chennai",), "chennai"),
    _City("Hyderabad", ("Hyderabad",), "hyderabad"),
    _City("Noida", ("Noida",), "noida"),
    _City("Ghaziabad", ("Ghaziabad",), "ghaziabad"),
    _City("Faridabad", ("Faridabad",), "faridabad"),
    _City("Ahmedabad", ("Ahmedabad",)),
    _City("Bhopal", ("Bhopal",)),
    _City("Chandigarh", ("Chandigarh",)),
    _City("Coimbatore", ("Coimbatore",)),
    _City("Dehradun", ("Dehradun",)),
    _City("Indore", ("Indore",)),
    _City("Jaipur", ("Jaipur",)),
    _City("Kolkata", ("Kolkata",)),
    _City("Lucknow", ("Lucknow",)),
    _City("Nagpur", ("Nagpur",)),
    _City("Patna", ("Patna",)),
    _City("Surat", ("Surat",)),
    _City("Thane", ("Thane",)),
    _City("Vadodara", ("Vadodara",)),
    _City("Visakhapatnam", ("Visakhapatnam", "Vizag")),
)

_PROPERTY_TYPE_ALIASES = (
    (
        re.compile(r"\b(?:apartments?|flats?)\b", re.IGNORECASE),
        PropertyType.APARTMENT,
    ),
    (
        re.compile(r"\b(?:independent\s+houses?|houses?)\b", re.IGNORECASE),
        PropertyType.INDEPENDENT_HOUSE,
    ),
    (re.compile(r"\bvillas?\b", re.IGNORECASE), PropertyType.VILLA),
    (re.compile(r"\bplots?\b", re.IGNORECASE), PropertyType.PLOT),
)
_SALE_TERMS = re.compile(
    r"\b(?:sale|sell|selling|buy|buying|purchase|purchasing)\b",
    re.IGNORECASE,
)
_RENT_TERMS = re.compile(
    r"\b(?:rent|rental|renting|lease|leasing)\b",
    re.IGNORECASE,
)



class SearchQueryResolver:
    @classmethod
    def ninety_nine_acres_params(cls, query: str) -> dict[str, str]:
        params: dict[str, str] = {}
        location_match = re.search(
            r"\b(?:in|at)\s+(.+)$",
            query,
            re.IGNORECASE,
            
        )
        if not location_match:
            raise QueryResolutionError(
                "99acres requires a location specified in the query "
                "after 'in' or 'at'; one could not be resolved."
            )
            
        location = location_match.group(1).strip(" ,")
        if not location:
            raise QueryResolutionError(
                "99acres requires a location specified in the query "
                "after 'in' or 'at'; one could not be resolved."
            )
        params["location"] = location
        bedroom_match = re.search(
            r"\b(\d+)\s*BHK\b",
            query,
            re.IGNORECASE,
        )
        if bedroom_match:
            params["bedrooms"] = bedroom_match.group(1)
        property_types = (
            (r"\bserviced\s+apartments?\b", "serviced_apartment"),
        (r"\bindependent\s+houses?\b", "independent_house"),
        (r"\bbuilder\s+floors?\b", "builder_floor"),
        (r"\bfarm\s+houses?\b", "farm_house"),
        (r"\bapartments?\b|\bflats?\b", "apartment"),
        (r"\bplots?\b", "plot"),
        (r"\bstudios?\b", "studio"),
            
        )
        for pattern, property_type in property_types:
            if re.search(pattern, query, re.IGNORECASE):
                params["property_type"] = property_type
                break
        params["service"] = cls._service(
            query,
            provider="99acres",
        )
        return params
            
        
       
       

    @classmethod
    def nobroker_params(cls, query: str) -> dict[str, str]:
        city = cls._city(query, provider="NoBroker")
        if city.city.nobroker_value is None:
            raise QueryResolutionError(
                f"NoBroker does not support the resolved city '{city.query_value}' "
                "according to its documented city values."
            )
        return {
            "service": cls._service(query, provider="NoBroker"),
            "city": city.city.nobroker_value,
        }

    @classmethod
    def housing_params(cls, query: str) -> dict[str, str]:
        city = cls._city(query, provider="Housing.com")
        return {
            "service": cls._service(query, provider="Housing.com"),
            "city": city.query_value,
        }

    @classmethod
    def magicbricks_params(cls, query: str) -> dict[str, str]:
        city = cls._city(query, provider="MagicBricks")
        property_type = cls._property_type(query)
        mapped_type = MagicBricksAdapter.PROPERTY_TYPE_MAP.get(property_type)
        if mapped_type is None:
            raise QueryResolutionError(
                "MagicBricks does not support the resolved property type "
                f"'{property_type.value}'."
            )
        return {"city": city.query_value, "property_type": mapped_type}

    @classmethod
    def _city(cls, query: str, provider: str) -> _ResolvedCity:
        candidates: list[tuple[int, int, _City, str]] = []
        aliases = sorted(
            (
                (alias, city)
                for city in _CITIES
                for alias in city.aliases
            ),
            key=lambda item: len(item[0]),
            reverse=True,
        )
        for alias, city in aliases:
            pattern = re.compile(rf"(?<!\w){re.escape(alias)}(?!\w)", re.IGNORECASE)
            candidates.extend(
                (match.start(), match.end(), city, match.group(0))
                for match in pattern.finditer(query)
            )

        selected: list[tuple[int, int, _City, str]] = []
        for candidate in sorted(
            candidates,
            key=lambda item: (item[0], -(item[1] - item[0])),
        ):
            start, end, _, _ = candidate
            if any(
                start < current_end and current_start < end
                for current_start, current_end, _, _ in selected
            ):
                continue
            selected.append(candidate)

        resolved = {
            city.name: _ResolvedCity(city=city, query_value=query_value)
            for _, _, city, query_value in selected
        }
        if not resolved:
            raise QueryResolutionError(
                f"Could not resolve a supported city for {provider} "
                "from the query."
            )
        if len(resolved) > 1:
            raise QueryResolutionError(
                f"The city is ambiguous for {provider}: the query contains "
                "multiple possible cities."
            )
        return next(iter(resolved.values()))

    @staticmethod
    def _service(query: str, provider: str) -> str:
        is_sale = _SALE_TERMS.search(query) is not None
        is_rent = _RENT_TERMS.search(query) is not None
        if is_sale and is_rent:
            raise QueryResolutionError(
                f"The query contains conflicting sale and rent intent for {provider}."
            )
        if is_sale:
            return "buy"
        if is_rent:
            return "rent"
        raise QueryResolutionError(
            f"Could not resolve a supported sale or rent service for {provider} "
            "from the query."
        )

    @staticmethod
    def _property_type(query: str) -> PropertyType:
        property_types = {
            property_type
            for pattern, property_type in _PROPERTY_TYPE_ALIASES
            if pattern.search(query)
        }
        if not property_types:
            raise QueryResolutionError(
                "Could not resolve a supported MagicBricks property type "
                "from the query."
            )
        if len(property_types) > 1:
            raise QueryResolutionError(
                "The query contains multiple possible property types for MagicBricks."
            )
        return next(iter(property_types))