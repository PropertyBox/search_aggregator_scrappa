import unittest

from app.adapters.magicbricks import MagicBricksAdapter
from app.modules.external_properties.providers.housing import HousingService
from app.modules.external_properties.providers.magicbricks import MagicBricksService
from app.modules.external_properties.providers.ninety_nine_acres import (
    NinetyNineAcresService,
)
from app.modules.external_properties.providers.nobroker import NoBrokerService
from app.modules.external_properties.query_resolver import (
    QueryResolutionError,
    SearchQueryResolver,
)


SEARCH_QUERY = "2 BHK flat for sale in Nizampet Hyderabad"


class RecordingScrappaClient:
    def __init__(self):
        self.calls = []

    async def get(self, endpoint, params=None):
        self.calls.append((endpoint, params))
        if endpoint == "/99acres/v1/search":
            return {"success": True, "data": {"properties": [{"id": "99"}]}}
        if endpoint == "/magicbricks/v1/search":
            return {"success": True, "data": {"items": [{"id": "mb"}]}}
        if endpoint in {"/nobroker/search", "/housing-com/search"}:
            return {"success": True, "data": {"listings": [{"id": "listing"}]}}
        raise AssertionError(f"Unexpected endpoint: {endpoint}")


class SearchQueryResolverTests(unittest.TestCase):
    def test_builds_provider_specific_parameters_from_query(self):
        self.assertEqual(
            SearchQueryResolver.nobroker_params(SEARCH_QUERY),
            {"service": "buy", "city": "hyderabad"},
        )
        self.assertEqual(
            SearchQueryResolver.housing_params(SEARCH_QUERY),
            {"service": "buy", "city": "Hyderabad"},
        )
        self.assertEqual(
            SearchQueryResolver.magicbricks_params(SEARCH_QUERY),
            {"city": "Hyderabad", "property_type": "flat"},
        )

    def test_resolves_rent_and_documented_city_aliases(self):
        self.assertEqual(
            SearchQueryResolver.nobroker_params("flat for rent in Bangalore"),
            {"service": "rent", "city": "bangalore"},
        )
        self.assertEqual(
            SearchQueryResolver.housing_params("flat for sale in Bangalore"),
            {"service": "buy", "city": "Bangalore"},
        )

    def test_missing_city_or_service_is_reported(self):
        with self.assertRaisesRegex(QueryResolutionError, "city"):
            SearchQueryResolver.nobroker_params("flats for sale")
        with self.assertRaisesRegex(QueryResolutionError, "service"):
            SearchQueryResolver.housing_params("apartments in Hyderabad")

    def test_unsupported_or_ambiguous_city_is_not_guessed(self):
        with self.assertRaisesRegex(QueryResolutionError, "does not support"):
            SearchQueryResolver.nobroker_params("flat for sale in Dehradun")
        with self.assertRaisesRegex(QueryResolutionError, "ambiguous"):
            SearchQueryResolver.housing_params(
                "flats for sale in Hyderabad and Pune"
            )

    def test_magicbricks_requires_a_supported_property_type(self):
        with self.assertRaisesRegex(QueryResolutionError, "property type"):
            SearchQueryResolver.magicbricks_params("property for sale in Hyderabad")

    def test_99acres_requires_an_explicit_landing_slug(self):
        slug = "flats-for-sale-in-hyderabad-ffid"
        self.assertEqual(
            SearchQueryResolver.ninety_nine_acres_params(
                f"search 99acres {slug}"
            ),
            {"slug": slug},
        )
        with self.assertRaisesRegex(QueryResolutionError, "landing slug"):
            SearchQueryResolver.ninety_nine_acres_params(SEARCH_QUERY)


class ProviderParameterTests(unittest.IsolatedAsyncioTestCase):
    async def test_each_provider_sends_only_its_verified_required_parameters(self):
        client = RecordingScrappaClient()
        providers = [
            (NinetyNineAcresService(client), "99acres flats-for-sale-in-hyderabad-ffid"),
            (MagicBricksService(MagicBricksAdapter(client)), SEARCH_QUERY),
            (NoBrokerService(client), SEARCH_QUERY),
            (HousingService(client), SEARCH_QUERY),
        ]

        for provider, query in providers:
            result = await provider.search(query, limit=7)
            self.assertEqual(len(result.items), 1)

        self.assertEqual(
            client.calls,
            [
                (
                    "/99acres/v1/search",
                    {"slug": "flats-for-sale-in-hyderabad-ffid"},
                ),
                (
                    "/magicbricks/v1/search",
                    {"city": "Hyderabad", "property_type": "flat"},
                ),
                (
                    "/nobroker/search",
                    {"service": "buy", "city": "hyderabad"},
                ),
                (
                    "/housing-com/search",
                    {"service": "buy", "city": "Hyderabad"},
                ),
            ],
        )
