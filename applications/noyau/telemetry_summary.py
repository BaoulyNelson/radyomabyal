import hashlib
import hmac
import logging
import os
import time
from datetime import datetime, timedelta, timezone

from django.contrib.auth import get_user_model
from django.conf import settings
from django.db import DatabaseError, connection
from django.db.models import Count, Q
from django.http import JsonResponse
from django.utils import timezone as django_timezone
from django.views.decorators.http import require_GET

logger = logging.getLogger(__name__)

PROJECT = {
    "code": "RADYO-MAB-YAL-FM",
    "name": "Radyo Mab Yal FM",
    "type": "radio_media",
    "environment": "production",
}


def _collect_user_metrics(now):
    month_ago = now - timedelta(days=30)
    user_model = get_user_model()
    user_counts = user_model.objects.aggregate(
        total=Count("id"),
        active_30d=Count(
            "id",
            filter=Q(is_active=True, last_login__gte=month_ago),
        ),
    )
    return {"users": user_counts}


@require_GET
def telemetry_summary(request):
    configured_hashes = [
        value.strip().lower()
        for value in getattr(
            settings,
            "TELEMETRY_TOKEN_SHA256",
            os.environ.get("TELEMETRY_TOKEN_SHA256", ""),
        ).split(",")
        if value.strip()
    ]
    if not configured_hashes:
        return JsonResponse({"detail": "Not found."}, status=404)

    scheme, separator, token = request.headers.get("Authorization", "").partition(" ")
    if not separator or scheme.lower() != "bearer" or not token.strip():
        return JsonResponse({"detail": "Authentication credentials were not provided."}, status=401)

    token_hash = hashlib.sha256(token.strip().encode("utf-8")).hexdigest()
    token_matches = False
    for configured_hash in configured_hashes:
        token_matches |= hmac.compare_digest(token_hash, configured_hash)
    if not token_matches:
        return JsonResponse({"detail": "Invalid telemetry token."}, status=401)

    started_at = time.perf_counter()
    database_ok = True
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        database_ok = False
        logger.exception("Telemetry database health check failed.")
    db_latency_ms = round((time.perf_counter() - started_at) * 1000, 2)

    now = django_timezone.now()
    payload = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace(
            "+00:00", "Z"
        ),
        "project": {
            **PROJECT,
            "app_version": os.environ.get("APP_VERSION") or None,
        },
        "capabilities": ["health"],
        "health": {
            "status": "ok" if database_ok else "down",
            "database_ok": database_ok,
            "db_latency_ms": db_latency_ms,
        },
    }
    if database_ok:
        try:
            payload.update(_collect_user_metrics(now))
        except DatabaseError:
            logger.exception("Telemetry user metrics query failed.")
            payload["health"]["status"] = "down"
            payload["health"]["database_ok"] = False
        else:
            payload["capabilities"].append("users")

    response = JsonResponse(payload)
    response["Cache-Control"] = "no-store"
    return response
