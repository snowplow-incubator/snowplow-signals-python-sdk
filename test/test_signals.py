import json

import httpx
import pytest
from respx import MockRouter

from snowplow_signals import (
    AttributeGroup,
    AttributeKey,
    FormulaAttribute,
    Service,
    Signals,
    SignalsAPIError,
    domain_userid,
)


class TestSignalsPublish:
    def test_publish_attribute_group_and_service(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        attribute_group = AttributeGroup(
            name="my_attribute_group",
            attribute_key=domain_userid,
            owner="test@example.com",
        )
        service = Service(
            name="my_service",
            attribute_groups=[attribute_group],
            owner="test@example.com",
        )

        # Verify that publish() sets is_published=True in the request
        def check_group_request(request):
            body = json.loads(request.content)
            assert body["is_published"] is True
            # Return an attribute group with is_published=True to verify end-to-end behavior
            return httpx.Response(
                200,
                json={
                    "name": "my_attribute_group",
                    "attribute_key": {"name": "user"},
                    "owner": "test@example.com",
                    "is_published": True,
                },
            )

        def check_service_request(request):
            body = json.loads(request.content)
            assert body["is_published"] is True
            return httpx.Response(
                200,
                json={
                    "name": "my_service",
                    "attribute_groups": [{"name": "my_attribute_group"}],
                    "owner": "test@example.com",
                    "is_published": True,
                },
            )

        group_mock = respx_mock.post(
            "http://localhost:8000/api/v1/registry/attribute_groups/"
        ).mock(side_effect=check_group_request)

        service_mock = respx_mock.post(
            "http://localhost:8000/api/v1/registry/services/"
        ).mock(side_effect=check_service_request)

        applied_objects = signals_client.publish(objects=[attribute_group, service])

        assert group_mock.called
        assert service_mock.called
        assert len(applied_objects) == 2
        assert applied_objects[0].is_published
        assert applied_objects[1].is_published

    def test_publish_key_group_and_service(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        custom_key = AttributeKey(
            name="custom_key",
        )
        attribute_group = AttributeGroup(
            name="my_attribute_group",
            attribute_key=custom_key,
            owner="contact@mail.com",
        )
        service = Service(
            name="my_service",
            attribute_groups=[attribute_group],
            owner="contact@mail.com",
        )

        # Verify all requests have is_published=True
        def check_key_request(request):
            body = json.loads(request.content)
            assert body["is_published"] is True
            return httpx.Response(
                200,
                json={
                    "name": "custom_key",
                    "is_published": True,
                },
            )

        def check_group_request(request):
            body = json.loads(request.content)
            assert body["is_published"] is True
            return httpx.Response(
                200,
                json={
                    "name": "my_attribute_group",
                    "attribute_key": {"name": "custom_key"},
                    "owner": "contact@mail.com",
                    "is_published": True,
                },
            )

        def check_service_request(request):
            body = json.loads(request.content)
            assert body["is_published"] is True
            return httpx.Response(
                200,
                json={
                    "name": "my_service",
                    "attribute_groups": [{"name": "my_attribute_group"}],
                    "owner": "contact@mail.com",
                    "is_published": True,
                },
            )

        key_mock = respx_mock.post(
            "http://localhost:8000/api/v1/registry/attribute_keys/"
        ).mock(side_effect=check_key_request)

        group_mock = respx_mock.post(
            "http://localhost:8000/api/v1/registry/attribute_groups/"
        ).mock(side_effect=check_group_request)

        service_mock = respx_mock.post(
            "http://localhost:8000/api/v1/registry/services/"
        ).mock(side_effect=check_service_request)

        applied_objects = signals_client.publish(
            objects=[attribute_group, service, custom_key]
        )

        assert key_mock.called
        assert group_mock.called
        assert service_mock.called
        assert len(applied_objects) == 3
        assert all(obj.is_published for obj in applied_objects)

    def test_already_existing_attribute_group(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        attribute_group = AttributeGroup(
            name="my_attribute_group",
            attribute_key=domain_userid,
            owner="test@example.com",
        )

        def check_publish_flag(request):
            body = json.loads(request.content)
            assert body["is_published"] is True
            return httpx.Response(
                200,
                json={
                    "name": "my_attribute_group",
                    "attribute_key": {"name": "user"},
                    "owner": "test@example.com",
                    "is_published": True,
                },
            )

        group_post_mock = respx_mock.post(
            "http://localhost:8000/api/v1/registry/attribute_groups/"
        ).mock(return_value=httpx.Response(400, json={}))

        group_put_mock = respx_mock.put(
            "http://localhost:8000/api/v1/registry/attribute_groups/my_attribute_group/versions/1"
        ).mock(side_effect=check_publish_flag)

        signals_client.publish(objects=[attribute_group])

        assert group_post_mock.called
        assert group_put_mock.called

    def test_publish_keeps_formula_attributes(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        # An SDK that dropped formula_attributes would delete a group's formulas
        # on update, since a PUT without the list removes them.
        attribute_group = AttributeGroup(
            name="carts",
            attribute_key=domain_userid,
            owner="test@example.com",
            formula_attributes=[
                FormulaAttribute(
                    name="abandonment_rate",
                    expression="carts_abandoned / carts_created",
                    default_value=0,
                )
            ],
        )

        def check_formulas_sent(request):
            body = json.loads(request.content)
            assert body["formula_attributes"] == [
                {
                    "name": "abandonment_rate",
                    "expression": "carts_abandoned / carts_created",
                    "default_value": 0,
                }
            ]
            return httpx.Response(
                200,
                json={
                    "name": "carts",
                    "attribute_key": {"name": "domain_userid"},
                    "owner": "test@example.com",
                    "is_published": True,
                    "formula_attributes": [
                        {
                            "name": "abandonment_rate",
                            "expression": "carts_abandoned / carts_created",
                            "default_value": 0,
                            "type": "double",
                        }
                    ],
                },
            )

        respx_mock.post("http://localhost:8000/api/v1/registry/attribute_groups/").mock(
            return_value=httpx.Response(400, json={})
        )
        respx_mock.put(
            "http://localhost:8000/api/v1/registry/attribute_groups/carts/versions/1"
        ).mock(side_effect=check_formulas_sent)

        [applied] = signals_client.publish(objects=[attribute_group])

        assert applied.formula_attributes == [
            FormulaAttribute(
                name="abandonment_rate",
                expression="carts_abandoned / carts_created",
                default_value=0,
            )
        ]

    @pytest.mark.parametrize(
        "service_kwargs, expected_body_access_mode",
        [
            ({"access_mode": "public"}, "public"),
            ({"access_mode": "authenticated"}, "authenticated"),
            # Left out, the field isn't sent, so an update keeps the stored mode.
            ({}, None),
        ],
    )
    def test_publish_service_access_mode_on_create_and_update(
        self,
        respx_mock: MockRouter,
        signals_client: Signals,
        service_kwargs: dict,
        expected_body_access_mode: str | None,
    ):
        service = Service(
            name="my_service",
            attribute_groups=[{"name": "my_attribute_group", "version": 1}],
            owner="test@example.com",
            **service_kwargs,
        )
        bodies = []

        def record_and_conflict(request):
            bodies.append(json.loads(request.content))
            return httpx.Response(400, json={})

        def record_and_respond(request):
            bodies.append(json.loads(request.content))
            return httpx.Response(
                200,
                json={
                    "name": "my_service",
                    "attribute_groups": [{"name": "my_attribute_group", "version": 1}],
                    "owner": "test@example.com",
                    "access_mode": "public",
                    "is_published": True,
                },
            )

        respx_mock.post("http://localhost:8000/api/v1/registry/services/").mock(
            side_effect=record_and_conflict
        )
        respx_mock.put(
            "http://localhost:8000/api/v1/registry/services/my_service"
        ).mock(side_effect=record_and_respond)

        [applied] = signals_client.publish(objects=[service])

        create_body, update_body = bodies
        for body in (create_body, update_body):
            assert body.get("access_mode") == expected_body_access_mode
        assert isinstance(applied, Service)
        assert applied.access_mode == "public"


class TestSignalsUnpublish:
    def test_unpublish_group_and_service(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        attribute_group = AttributeGroup(
            name="my_attribute_group",
            attribute_key=domain_userid,
            owner="test@example.com",
            is_published=True,  # Start as published
        )
        service = Service(
            name="my_service",
            attribute_groups=[attribute_group],
            owner="test@example.com",
            is_published=True,  # Start as published
        )

        # Verify that unpublish() sets is_published=False in the request
        def check_group_request(request):
            body = json.loads(request.content)
            assert body["is_published"] is False
            return httpx.Response(
                200,
                json={
                    "name": "my_attribute_group",
                    "attribute_key": {"name": "user"},
                    "owner": "test@example.com",
                    "is_published": False,
                },
            )

        def check_service_request(request):
            body = json.loads(request.content)
            assert body["is_published"] is False
            return httpx.Response(
                200,
                json={
                    "name": "my_service",
                    "attribute_groups": [{"name": "my_attribute_group"}],
                    "owner": "test@example.com",
                    "is_published": False,
                },
            )

        group_mock = respx_mock.post(
            "http://localhost:8000/api/v1/registry/attribute_groups/"
        ).mock(side_effect=check_group_request)

        service_mock = respx_mock.post(
            "http://localhost:8000/api/v1/registry/services/"
        ).mock(side_effect=check_service_request)

        unpublished_objects = signals_client.unpublish(
            objects=[attribute_group, service]
        )

        assert group_mock.called
        assert service_mock.called
        assert len(unpublished_objects) == 2
        assert not unpublished_objects[0].is_published
        assert not unpublished_objects[1].is_published


class TestSignalsDelete:
    def test_delete_attribute_group_and_service(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        attribute_group = AttributeGroup(
            name="my_attribute_group",
            attribute_key=domain_userid,
            owner="test@example.com",
        )
        service = Service(
            name="my_service",
            attribute_groups=[attribute_group],
            owner="test@example.com",
        )

        group_delete_mock = respx_mock.delete(
            "http://localhost:8000/api/v1/registry/attribute_groups/my_attribute_group/versions/1"
        ).mock(return_value=httpx.Response(200, json={}))

        service_delete_mock = respx_mock.delete(
            "http://localhost:8000/api/v1/registry/services/my_service"
        ).mock(return_value=httpx.Response(200, json={}))

        result = signals_client.delete(objects=[attribute_group, service])

        assert group_delete_mock.called
        assert service_delete_mock.called
        assert result is None


class TestSignalsGetAttributeGroup:
    def test_get_attribute_group_keeps_formula_attributes(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        respx_mock.get(
            "http://localhost:8000/api/v1/registry/attribute_groups/carts"
        ).mock(
            return_value=httpx.Response(
                200,
                json={
                    "name": "carts",
                    "version": 3,
                    "attribute_key": {"name": "domain_userid", "blobl_path": None},
                    "attribute_key_or_name": "domain_userid",
                    "full_name": "carts_v3",
                    "feast_name": "carts_v3",
                    "stream_source_name": None,
                    "owner": "test@example.com",
                    "formula_attributes": [
                        {
                            "name": "abandonment_rate",
                            "expression": "carts_abandoned / carts_created",
                            "default_value": 0,
                            "type": "double",
                        }
                    ],
                },
            )
        )

        group = signals_client.get_attribute_group("carts")

        assert [
            formula.model_dump(exclude_none=True)
            for formula in group.formula_attributes or []
        ] == [
            {
                "name": "abandonment_rate",
                "expression": "carts_abandoned / carts_created",
                "default_value": 0,
                "type": "double",
            }
        ]


class TestSignalsGetAttributes:
    def test_get_service_attributes(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        api_response = {
            "domain_userid": ["user-123"],
            "page_views_count": [10],
        }
        respx_mock.post(
            "http://localhost:8000/api/v1/get-online-attributes",
            json__service="my_service",
            json__attribute_keys={"domain_userid": ["user-123"]},
        ).mock(return_value=httpx.Response(200, json=api_response))

        response = signals_client.get_service_attributes(
            name="my_service", attribute_key="domain_userid", identifier="user-123"
        )

        assert response["domain_userid"] == "user-123"
        assert response["page_views_count"] == 10

    def test_get_group_attributes(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        api_response = {
            "domain_userid": ["user-123"],
            "page_views_count": [10],
        }
        respx_mock.post(
            "http://localhost:8000/api/v1/get-online-attributes",
            json__attribute_keys={"domain_userid": ["user-123"]},
            json__attributes=["my_attribute_group_v1:page_views_count"],
        ).mock(return_value=httpx.Response(200, json=api_response))

        response = signals_client.get_group_attributes(
            name="my_attribute_group",
            version=1,
            attributes=["page_views_count"],
            attribute_key="domain_userid",
            identifier="user-123",
        )
        assert response["domain_userid"] == "user-123"
        assert response["page_views_count"] == 10


class TestSignalsAttributeGroupDataPurge:
    DATA_URL = (
        "http://localhost:8000/api/v1/registry/attribute_groups/carts/versions/2/data"
    )

    def test_get_attribute_group_data_status(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        # Arrange
        respx_mock.get(self.DATA_URL).mock(
            return_value=httpx.Response(
                200,
                json={
                    "status": "present",
                    "another_purge_running": False,
                    "deleted_attributes": ["carts_abandoned"],
                    "kept_attributes": [
                        {
                            "name": "carts_created",
                            "shared_with": [{"name": "carts", "version": 3}],
                        }
                    ],
                },
            )
        )

        # Act
        status = signals_client.get_attribute_group_data_status(name="carts", version=2)

        # Assert
        assert status.status == "present"
        assert status.another_purge_running is False
        assert status.deleted_attributes == ["carts_abandoned"]
        assert status.kept_attributes[0].name == "carts_created"
        assert status.kept_attributes[0].shared_with[0].name == "carts"
        assert status.kept_attributes[0].shared_with[0].version == 3

    def test_purge_attribute_group_data(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        # Arrange
        purge_mock = respx_mock.delete(self.DATA_URL).mock(
            return_value=httpx.Response(
                202,
                json={"deleted_attributes": ["carts_abandoned"], "kept_attributes": []},
            )
        )

        # Act
        result = signals_client.purge_attribute_group_data(name="carts", version=2)

        # Assert
        assert purge_mock.call_count == 1
        assert result.deleted_attributes == ["carts_abandoned"]
        assert result.kept_attributes == []

    def test_purge_attribute_group_data_raises_on_conflict(
        self, respx_mock: MockRouter, signals_client: Signals
    ):
        # Arrange
        respx_mock.delete(self.DATA_URL).mock(
            return_value=httpx.Response(
                409, json={"detail": "Another attribute group's data is being deleted"}
            )
        )

        # Act / Assert
        with pytest.raises(SignalsAPIError) as error:
            signals_client.purge_attribute_group_data(name="carts", version=2)
        assert error.value.status_code == 409
