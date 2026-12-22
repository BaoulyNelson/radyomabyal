import hashlib
from unittest.mock import Mock, patch

from django.db import DatabaseError
from django.test import SimpleTestCase, override_settings
from django.utils import timezone

from applications.noyau.telemetry_summary import _collect_user_metrics

TOKEN = "test-telemetry-token"
TOKEN_HASH = hashlib.sha256(TOKEN.encode("utf-8")).hexdigest()
ENDPOINT = "/api/superadmin/telemetry/summary/"


@override_settings(TELEMETRY_TOKEN_SHA256=TOKEN_HASH)
class TelemetrySummaryTests(SimpleTestCase):
    def test_requires_a_valid_bearer_token(self):
        response = self.client.get(ENDPOINT)
        self.assertEqual(response.status_code, 401)

        response = self.client.get(
            ENDPOINT,
            HTTP_AUTHORIZATION="Bearer wrong-token",
        )
        self.assertEqual(response.status_code, 401)

    def test_returns_hub_schema_for_authenticated_request(self):
        with patch("applications.noyau.telemetry_summary.connection"):
            with patch(
                "applications.noyau.telemetry_summary._collect_user_metrics",
                return_value={"users": {"total": 0, "active_30d": 0}},
            ):
                response = self.client.get(
                    ENDPOINT,
                    HTTP_AUTHORIZATION=f"Bearer {TOKEN}",
                )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response["Cache-Control"], "no-store")
        self.assertEqual(response.json()["schema_version"], "1.0")
        self.assertEqual(response.json()["project"]["code"], "RADYO-MAB-YAL-FM")
        self.assertEqual(response.json()["project"]["type"], "radio_media")
        self.assertTrue(response.json()["health"]["database_ok"])
        self.assertTrue(response.json()["generated_at"].endswith("Z"))

    def test_reports_registered_and_recently_active_users(self):
        now = timezone.now()
        manager = Mock()
        manager.objects.aggregate.return_value = {"total": 2, "active_30d": 1}
        with patch(
            "applications.noyau.telemetry_summary.get_user_model",
            return_value=manager,
        ):
            data = _collect_user_metrics(now)

        self.assertEqual(data, {"users": {"total": 2, "active_30d": 1}})
        manager.objects.aggregate.assert_called_once()

    def test_reports_database_failure_without_leaking_exception(self):
        with patch("applications.noyau.telemetry_summary.connection") as database:
            database.cursor.side_effect = DatabaseError("database failure")
            response = self.client.get(
                ENDPOINT,
                HTTP_AUTHORIZATION=f"Bearer {TOKEN}",
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["health"]["status"], "down")
        self.assertFalse(response.json()["health"]["database_ok"])
        self.assertNotIn("database failure", response.content.decode())

    @override_settings(TELEMETRY_TOKEN_SHA256="")
    def test_returns_not_found_when_token_is_not_configured(self):
        response = self.client.get(
            ENDPOINT,
            HTTP_AUTHORIZATION=f"Bearer {TOKEN}",
        )

        self.assertEqual(response.status_code, 404)

    def test_rejects_non_get_requests(self):
        response = self.client.post(ENDPOINT)

        self.assertEqual(response.status_code, 405)
