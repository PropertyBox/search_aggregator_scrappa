from dataclasses import dataclass
from typing import Any, Protocol


class ProviderUnavailableError(Exception):
    pass


@dataclass
class ProviderResponse:
    items: list[dict[str, Any]]


def extract_items(response: Any, keys: tuple[str, ...]) -> list[dict[str, Any]]:
    if not isinstance(response, dict) or response.get("success") is False:
        raise RuntimeError("Provider search request failed")

    data = response.get("data", response)
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        items = next(
            (data[key] for key in keys if isinstance(data.get(key), list)),
            None,
        )
    else:
        items = None

    if items is None:
        raise RuntimeError("Provider returned an invalid response")
    return [item for item in items if isinstance(item, dict)]


class ExternalPropertyProvider(Protocol):
    async def search(
        self,
        query: str,
        limit: int,
    ) -> ProviderResponse:
        ...