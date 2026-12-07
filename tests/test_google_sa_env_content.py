"""GOOGLE_SERVICE_ACCOUNT_JSON (key content in env) works when no file path is set.

Handoff delivers secrets as environment content through `handoff-with`, never
as files. These tests never touch the network.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import google_auth  # noqa: E402


def _sa_json() -> str:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()
    return json.dumps({
        "type": "service_account",
        "project_id": "p",
        "private_key_id": "k",
        "private_key": pem,
        "client_email": "sa@p.iam.gserviceaccount.com",
        "client_id": "1",
        "token_uri": "https://oauth2.googleapis.com/token",
    })


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(google_auth, "CONFIG_PATH", str(tmp_path / "google-api.json"))
    monkeypatch.setattr(google_auth, "TOKEN_PATH", str(tmp_path / "oauth-token.json"))
    for name in ("GOOGLE_APPLICATION_CREDENTIALS", "CLAUDE_SEO_GOOGLE_AUTH", "GOOGLE_API_KEY",
                 "GOOGLE_SERVICE_ACCOUNT_JSON", "GA4_PROPERTY_ID"):
        monkeypatch.delenv(name, raising=False)
    gcloud = tmp_path / "gcloud"
    gcloud.mkdir()
    monkeypatch.setenv("CLOUDSDK_CONFIG", str(gcloud))


def test_env_content_builds_credentials(isolated, monkeypatch):
    monkeypatch.setenv("GOOGLE_SERVICE_ACCOUNT_JSON", _sa_json())
    creds = google_auth.get_service_account_credentials(["https://www.googleapis.com/auth/webmasters.readonly"])
    assert creds is not None
    assert creds.service_account_email == "sa@p.iam.gserviceaccount.com"


def test_check_reports_configured_from_env_only(isolated, monkeypatch, capsys):
    monkeypatch.setenv("GOOGLE_SERVICE_ACCOUNT_JSON", _sa_json())
    monkeypatch.setenv("GA4_PROPERTY_ID", "properties/1")
    for service in ("gsc", "ga4"):
        result = google_auth.check_credentials(service)
        assert result["available"] is True
        assert result["method"] == "service_account"
    assert google_auth.detect_tier()["tier"] == 2
    assert "PRIVATE KEY" not in json.dumps(result)


def test_invalid_env_content_is_ignored(isolated, monkeypatch):
    monkeypatch.setenv("GOOGLE_SERVICE_ACCOUNT_JSON", "not json")
    assert google_auth.get_service_account_credentials(["s"]) is None
    assert google_auth.check_credentials("gsc")["available"] is False


def test_file_path_keeps_precedence(isolated, monkeypatch, tmp_path):
    monkeypatch.setenv("GOOGLE_SERVICE_ACCOUNT_JSON", _sa_json())
    monkeypatch.setenv("GOOGLE_APPLICATION_CREDENTIALS", str(tmp_path / "missing.json"))
    assert google_auth.get_service_account_credentials(["s"]) is None
    assert google_auth.check_credentials("gsc")["available"] is False
