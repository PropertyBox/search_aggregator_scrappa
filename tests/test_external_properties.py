import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.modules.external_properties.controller import router
from app.modules.external_properties.dto import SearchPropertiesRequest
from app.modules.external_properties.mapper import normalize_property
from app.modules.external_properties.providers.base import ProviderResponse
from app.modules.external_properties.service import ExternalPropertiesService
from app.schemas.common import SourceName


def make_request(**overrides):
    payload = {"query": "Find 2 BHK flats for sale in Nizampet Hyderabad"}
    payload.update(overrides)
    return SearchPropertiesRequest.model_validate(payload)


class StubProvider:
    def __init__(self, items=None, error=None):
        self.items = items or []
        self.error = error

    async def search(self, query, limit):
        if self.error:
            raise self.error
        return ProviderResponse(items=self.items[:limit])


class FakeScrappaClient:
    def __init__(self):
        self.calls = []

    async def get(self, endpoint, params=None):
        self.calls.append((endpoint, params))
        property_item = {
            "id": endpoint,
            "title": "2 BHK Apartment for Sale",
            "description": "Listing description",
            "property_type": "apartment",
            "listing_type": "sale",
            "price": 4_500_000,
            "city": "Hyderabad",
            "locality": "Nizampet",
            "url": f"https://example.com/{endpoint.replace('/', '-')}",
        }
        if endpoint == "/99acres/v1/search":
            return {"success": True, "data": {"properties": [property_item], "count": 1, "has_more": False}}
        if endpoint == "/magicbricks/v1/search":
            return {"success": True, "data": {"items": [property_item], "total": 1, "has_more": False}}
        if endpoint == "/nobroker/search":
            return {"success": True, "data": {"listings": [property_item], "has_more": False}}
        if endpoint == "/housing-com/search":
            return {"success": True, "data": {"listings": [property_item], "has_more": False}}
        if endpoint == "/youtube/search":
            return {
                "results": [
                    {
                        "type": "video",
                        "id": "video-id",
                        "title": "Property walkthrough",
                        "description": "Video description",
                        "thumbnail": "https://example.com/thumbnail.jpg",
                        "channel": {"name": "Property Channel", "url": "https://youtube.com/@property"},
                    }
                ]
            }
        raise AssertionError(f"Unexpected Scrappa endpoint: {endpoint}")


class RequestValidationTests(unittest.TestCase):
    def test_valid_query(self):
        request = make_request()
        self.assertEqual(request.query, "Find 2 BHK flats for sale in Nizampet Hyderabad")

    def test_missing_query_is_rejected(self):
        with self.assertRaises(ValidationError):
            SearchPropertiesRequest.model_validate({})

    def test_empty_query_is_rejected(self):
        with self.assertRaises(ValidationError):
            SearchPropertiesRequest.model_validate({"query": "  "})

    def test_non_query_fields_are_rejected(self):
        with self.assertRaises(ValidationError):
            SearchPropertiesRequest.model_validate(
                {"query": "apartments", "location": {"city": "Hyderabad"}}
            )


class PropertyMappingTests(unittest.TestCase):
    def test_normalizes_property_response_fields(self):
        property_item = normalize_property(
            {
                "id": 123,
                "heading": "2 BHK Apartment for Sale",
                "description": "Listing details",
                "property_type": "Multistorey Apartment",
                "listing_type": "buy",
                "price": 4_500_000,
                "price_display": "45 Lakhs",
                "currency": "INR",
                "city": "Hyderabad",
                "locality": "Nizampet",
                "bedrooms": 2,
                "bathrooms": 2,
                "area": {"value": 1200, "unit": "sq.ft"},
                "images": ["https://example.com/image.jpg"],
                "url": "https://example.com/property/123",
            },
            SourceName.ACRES_99,
        )

        self.assertEqual(property_item.id, "99acres:123")
        self.assertEqual(property_item.source_id, "123")
        self.assertEqual(property_item.property_type, "apartment")
        self.assertEqual(property_item.listing_type, "sale")
        self.assertEqual(property_item.price.amount, 4_500_000)
        self.assertEqual(property_item.location.locality, "Nizampet")
        self.assertEqual(property_item.specifications.area, 1200)
        self.assertEqual(property_item.media.images, ["https://example.com/image.jpg"])

    def test_youtube_fields_map_to_common_media_and_contact(self):
        video = normalize_property(
            {
                "type": "video",
                "id": "video-1",
                "title": "Flat walkthrough",
                "description": "Video description",
                "thumbnail": "https://example.com/thumb.jpg",
                "url": "https://youtube.com/watch?v=video-1",
                "channel": {"name": "Property Channel", "url": "https://youtube.com/@property"},
            },
            SourceName.YOUTUBE,
        )

        self.assertEqual(video.listing_url, "https://youtube.com/watch?v=video-1")
        self.assertEqual(video.media.images, ["https://example.com/thumb.jpg"])
        self.assertEqual(video.media.videos, [video.listing_url])
        self.assertEqual(video.contact["channel_name"], "Property Channel")
        self.assertIsNone(video.price.amount)

    def test_missing_youtube_url_is_not_synthesized_from_video_id(self):
        video = normalize_property(
            {"type": "video", "id": "video-1"},
            SourceName.YOUTUBE,
        )

        self.assertIsNone(video.listing_url)
        self.assertEqual(video.media.videos, [])

    def test_missing_optional_fields_are_null_or_empty(self):
        property_item = normalize_property({}, SourceName.HOUSING)

        self.assertIsNone(property_item.source_id)
        self.assertIsNone(property_item.title)
        self.assertIsNone(property_item.price.amount)
        self.assertEqual(property_item.media.images, [])
        self.assertEqual(property_item.media.videos, [])

    def test_formatted_price_is_not_converted_to_a_false_amount(self):
        property_item = normalize_property(
            {"price": {"display": "45 Lakhs", "currency": "INR"}},
            SourceName.HOUSING,
        )

        self.assertIsNone(property_item.price.amount)
        self.assertEqual(property_item.price.display, "45 Lakhs")


class AggregationTests(unittest.IsolatedAsyncioTestCase):
    @staticmethod
    def item(source_id, title=None, url=None):
        item = {"id": source_id}
        if title is not None:
            item["title"] = title
        if url is not None:
            item["url"] = url
        return item

    async def test_successful_results_from_all_five_providers(self):
        providers = {
            source.value: StubProvider([self.item(source.value, source.value)])
            for source in SourceName
        }
        response = await ExternalPropertiesService(providers).search(
            make_request()
        )

        self.assertTrue(response.success)
        self.assertEqual(len(response.data.sources), 5)
        self.assertTrue(all(source.success for source in response.data.sources.values()))
        self.assertEqual(response.data.total_results, 5)

    async def test_partial_provider_failure_does_not_fail_search(self):
        providers = {
            SourceName.MAGICBRICKS.value: StubProvider(
                [self.item("ok", "Listing")]
            ),
            SourceName.HOUSING.value: StubProvider(error=RuntimeError("secret-value")),
        }
        response = await ExternalPropertiesService(providers).search(
            make_request()
        )

        self.assertTrue(response.success)
        self.assertTrue(response.data.sources[SourceName.MAGICBRICKS.value].success)
        failed = response.data.sources[SourceName.HOUSING.value]
        self.assertFalse(failed.success)
        self.assertEqual(failed.error, "Provider request failed")
        self.assertNotIn("secret-value", failed.error)

    async def test_all_provider_failures_return_a_fault_tolerant_response(self):
        providers = {
            source.value: StubProvider(error=RuntimeError("failure"))
            for source in SourceName
        }
        response = await ExternalPropertiesService(providers).search(
            make_request()
        )

        self.assertFalse(response.success)
        self.assertEqual(response.message, "All external property providers failed")
        self.assertEqual(response.data.properties, [])
        self.assertTrue(all(not source.success for source in response.data.sources.values()))

    async def test_duplicate_source_ids_and_listing_urls_are_removed(self):
        providers = {
            SourceName.MAGICBRICKS.value: StubProvider(
                [
                    self.item("same-id", "Original", "https://example.com/a/"),
                    self.item("same-id", "Repeated source id", "https://example.com/b"),
                ]
            ),
            SourceName.HOUSING.value: StubProvider(
                [self.item("other-id", "Repeated URL", "https://EXAMPLE.com/a")]
            ),
        }
        response = await ExternalPropertiesService(providers).search(
            make_request()
        )

        self.assertEqual(response.data.total_results, 1)
        self.assertEqual(response.data.properties[0].title, "Original")


class ApiRouteTests(unittest.TestCase):
    def test_search_route_returns_unified_provider_response(self):
        app = FastAPI()
        app.include_router(router)
        scrappa_client = FakeScrappaClient()
        app.state.scrappa_client = scrappa_client
        test_settings = SimpleNamespace(
            external_properties_99acres_enabled=True,
            external_properties_magicbricks_enabled=True,
            external_properties_nobroker_enabled=True,
            external_properties_housing_enabled=True,
            external_properties_youtube_enabled=True,
        )

        payload = {"query": "Find 2 BHK flats for sale in Nizampet Hyderabad"}
        with patch("app.modules.external_properties.controller.settings", test_settings):
            with TestClient(app) as client:
                response = client.post(
                    "/api/v1/external-properties/search",
                    json=payload,
                )

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertTrue(body["success"])
        self.assertEqual(len(body["data"]["sources"]), 5)
        self.assertTrue(body["data"]["sources"]["youtube"]["success"])
        self.assertFalse(body["data"]["sources"]["99acres"]["success"])
        self.assertTrue(body["data"]["sources"]["magicbricks"]["success"])
        self.assertTrue(body["data"]["sources"]["nobroker"]["success"])
        self.assertTrue(body["data"]["sources"]["housing"]["success"])
        self.assertEqual(
            {endpoint for endpoint, _ in scrappa_client.calls},
            {
                "/magicbricks/v1/search",
                "/nobroker/search",
                "/housing-com/search",
                "/youtube/search",
            },
        )
        youtube_params = next(
            params
            for endpoint, params in scrappa_client.calls
            if endpoint == "/youtube/search"
        )
        self.assertEqual(youtube_params["query"], payload["query"])
        self.assertNotIn("pagination", body["data"])
        self.assertEqual(
            {property_item["source"] for property_item in body["data"]["properties"]},
            {"magicbricks", "nobroker", "housing", "youtube"},
        )


if __name__ == "__main__":
    unittest.main()