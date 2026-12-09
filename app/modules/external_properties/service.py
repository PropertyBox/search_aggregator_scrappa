import asyncio
from collections.abc import Iterable

from app.modules.external_properties.providers.telegram import TelegramService
import httpx

from app.clients.scrappa_client import ScrappaClient
from app.adapters.magicbricks import MagicBricksAdapter
from app.modules.external_properties.dto import (
    ExternalProperty,
    ProviderStatus,
    SearchPropertiesData,
    SearchPropertiesRequest,
    SearchPropertiesResponse,
)
from app.modules.external_properties.mapper import canonical_url, normalize_property
from app.modules.external_properties.providers.base import (
    ExternalPropertyProvider,
    ProviderResponse,
    ProviderUnavailableError,
)
from app.modules.external_properties.providers.housing import HousingService
from app.modules.external_properties.providers.magicbricks import MagicBricksService
from app.modules.external_properties.providers.ninety_nine_acres import NinetyNineAcresService
from app.modules.external_properties.providers.nobroker import NoBrokerService
from app.modules.external_properties.providers.youtube import YouTubeService
from app.modules.external_properties.providers.instagram import InstagramService
from app.modules.external_properties.providers.facebook import FacebookService

from app.schemas.common import SourceName


DEFAULT_PROVIDER_LIMIT = 20


def build_providers(client: ScrappaClient) -> dict[str, ExternalPropertyProvider]:
    return {
        SourceName.ACRES_99.value: NinetyNineAcresService(client),
        SourceName.MAGICBRICKS.value: MagicBricksService(MagicBricksAdapter(client)),
        SourceName.NOBROKER.value: NoBrokerService(client),
        SourceName.HOUSING.value: HousingService(client),
        SourceName.YOUTUBE.value: YouTubeService(client),
        SourceName.INSTAGRAM.value: InstagramService(client),  # Placeholder for InstagramService
        SourceName.FACEBOOK.value: FacebookService(client),  # Placeholder for FacebookService
        SourceName.TELEGRAM.value: TelegramService(client),  # Placeholder for TelegramService
    }


class ExternalPropertiesService:
    def __init__(
        self,
        providers: dict[str, ExternalPropertyProvider],
        enabled_providers: set[str] | None = None,
    ):
        self.providers = providers
        self.enabled_providers = (
            set(providers) if enabled_providers is None else enabled_providers
        )

    async def search(
        self,
        request: SearchPropertiesRequest,
    ) -> SearchPropertiesResponse:
        provider_names = list(self.providers)
        enabled_names = [
            name for name in provider_names if name in self.enabled_providers
        ]

        results = await asyncio.gather(
            *(
                self.providers[name].search(request.query, DEFAULT_PROVIDER_LIMIT)
                for name in enabled_names
            ),
            return_exceptions=True,
        )

        source_statuses: dict[str, ProviderStatus] = {}
        normalized_by_source: dict[str, list[ExternalProperty]] = {}
        successful_sources = 0

        for name in provider_names:
            if name not in self.enabled_providers:
                source_statuses[name] = ProviderStatus(
                    success=False,
                    error="Provider disabled",
                )
                normalized_by_source[name] = []
                continue

            result = results[enabled_names.index(name)]
            if isinstance(result, BaseException):
                source_statuses[name] = ProviderStatus(
                    success=False,
                    error=self._safe_error(result),
                )
                normalized_by_source[name] = []
                continue

            if not isinstance(result, ProviderResponse):
                source_statuses[name] = ProviderStatus(
                    success=False,
                    error="Provider returned an invalid response",
                )
                normalized_by_source[name] = []
                continue

            normalized = []
            source = SourceName(name)
            for item in result.items:
                try:
                    property_item = normalize_property(item, source)
                except (TypeError, ValueError):
                    continue
                normalized.append(property_item)

            source_statuses[name] = ProviderStatus(
                success=True,
                count=len(normalized),
            )
            normalized_by_source[name] = normalized
            successful_sources += 1
            

        # unique_properties = self._deduplicate(
        #     property_item
        #     for name in provider_names
        #     for property_item in normalized_by_source[name]
        # )
        
        all_properties= [
            property_item
            for name in provider_names
            for property_item in normalized_by_source[name]
        ]

        any_success = successful_sources > 0

        return SearchPropertiesResponse(
            success=any_success,
            message=(
                "External properties fetched successfully"
                if any_success
                else "All external property providers failed"
            ),
            data=SearchPropertiesData(
                properties=all_properties,
                sources=source_statuses,
                total_results=len(all_properties),
            ),
        )

    @staticmethod
    def _safe_error(error: BaseException) -> str:
        if isinstance(error, ProviderUnavailableError):
            return str(error)
        if isinstance(error, httpx.TimeoutException):
            return "Provider request timed out"
        if isinstance(error, httpx.HTTPStatusError):
            return f"Provider returned HTTP {error.response.status_code}"
        return "Provider request failed"

    @staticmethod
    def _deduplicate(properties: Iterable[ExternalProperty]) -> list[ExternalProperty]:
        unique = []
        source_ids = set()
        listing_urls = set()

        for property_item in properties:
            source_id = (
                (property_item.source.value, property_item.source_id)
                if property_item.source_id
                else None
            )
            listing_url = canonical_url(property_item.listing_url)
            if (
                (source_id and source_id in source_ids)
                or (listing_url and listing_url in listing_urls)
            ):
                continue

            unique.append(property_item)
            if source_id:
                source_ids.add(source_id)
            if listing_url:
                listing_urls.add(listing_url)

        return unique


def enabled_provider_names(settings) -> set[str]:
    toggles = {
        SourceName.ACRES_99.value: settings.external_properties_99acres_enabled,
        SourceName.MAGICBRICKS.value: settings.external_properties_magicbricks_enabled,
        SourceName.NOBROKER.value: settings.external_properties_nobroker_enabled,
        SourceName.HOUSING.value: settings.external_properties_housing_enabled,
        SourceName.YOUTUBE.value: settings.external_properties_youtube_enabled,
        SourceName.INSTAGRAM.value: settings.external_properties_instagram_enabled,
        SourceName.FACEBOOK.value: settings.external_properties_facebook_enabled,
        SourceName.TELEGRAM.value: settings.external_properties_telegram_enabled,
    }
    return {name for name, enabled in toggles.items() if enabled}