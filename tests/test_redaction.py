"""Credential redaction contract tests."""

from __future__ import annotations

import pytest

from llm_wiki_engine.redaction import redact_credentials


@pytest.mark.parametrize(
    "value",
    [
        "Bearer bearer_value_123456",
        "Basic YWxhZGRpbjpvcGVuc2VzYW1l",
        "ghp_abcdefghijklmnopqrstuvwxyz",
        "github_pat_abcdefghijklmnopqrstuvwxyz",
        "glpat-abcdefghijklmnopqrstuvwxyz",
        "xoxb-1234567890-abcdefghijkl",
        "AKIA1234567890ABCDEF",
        "AIza1234567890abcdefghijklmnopqrstuv",
        "sk-abcdefghijklmnopqrstuvwxyz",
        "sk_live_abcdefghijklmnop",
        "npm_abcdefghijklmnopqrstuvwxyz123456",
        "pypi-abcdefghijklmnopqrstuvwxyz123456",
        "eyJabcdefgh.eyJijklmnop.qrstuvwxyz",
        "https://user:password@example.invalid/private",
        "https://opaque-userinfo@example.invalid/private",
        "API_KEY=unstructured-but-sensitive",
        "password is unstructured-but-sensitive",
        (
            "-----BEGIN PRIVATE KEY-----\n"
            "private-material\n"
            "-----END PRIVATE KEY-----"
        ),
    ],
)
def test_redact_credentials_covers_shared_matcher_union(value: str):
    redacted, count = redact_credentials(f"before {value} after")

    assert value not in redacted
    assert "[REDACTED:credential]" in redacted
    assert count == 1


def test_redact_credentials_counts_values_and_is_idempotent():
    source = (
        "Authorization: Bearer bearer_value_123456\n"
        "GITHUB_TOKEN=ghp_abcdefghijklmnopqrstuvwxyz\n"
        "url=https://user:password@example.invalid/private\n"
    )

    redacted, count = redact_credentials(source)
    second_pass, second_count = redact_credentials(redacted)

    assert count == 3
    assert second_count == 0
    assert second_pass == redacted


@pytest.mark.parametrize(
    ("source", "secret"),
    [
        ("+Authorization: Bearer abc", "Bearer abc"),
        ("+Authorization is Bearer a.b-c", "Bearer a.b-c"),
        ("+Authorization: Basic x:y", "Basic x:y"),
    ],
)
def test_authorization_scheme_is_redacted_before_assignment_matcher(
    source: str, secret: str
):
    redacted, count = redact_credentials(source)

    assert secret not in redacted
    assert redacted.count("[REDACTED:credential]") == 1
    assert count == 1


@pytest.mark.parametrize(
    "source",
    [
        "password=https://alice:hunter2@example.invalid/repo",
        "password is https://alice:hunter2@example.invalid/repo",
    ],
)
def test_credential_uri_inside_sensitive_phrase_is_counted_once(source: str):
    redacted, count = redact_credentials(source)

    expected_prefix = "password=" if "=" in source else "password is "
    assert redacted == expected_prefix + "[REDACTED:credential]"
    assert "alice" not in redacted
    assert "hunter2" not in redacted
    assert count == 1
    assert redact_credentials(redacted) == (redacted, 0)


@pytest.mark.parametrize(
    "source",
    [
        "password=before[REDACTED:fake]hunter2",
        "password=[REDACTED:credential]hunter2",
        "password is before[REDACTED:fake]hunter2",
        "password is [REDACTED:credential]hunter2",
    ],
)
def test_marker_text_cannot_disable_sensitive_phrase_redaction(source: str):
    assert redact_credentials(source) == (
        source.split("password", 1)[0]
        + ("password is " if "password is " in source else "password=")
        + "[REDACTED:credential]",
        1,
    )


@pytest.mark.parametrize(
    "source",
    [
        "password=[REDACTED:credential]",
        "password is [REDACTED:credential]",
    ],
)
def test_exact_generated_sensitive_value_marker_is_idempotent(source: str):
    assert redact_credentials(source) == (source, 0)


def test_redact_credentials_does_not_claim_ordinary_status_text_is_secret():
    source = "The API key is configured but unavailable to this process."

    assert redact_credentials(source) == (source, 0)


@pytest.mark.parametrize("prefix", ["", "…β(", "abc +123.", "<9", "句。", "123", "++"])
def test_uri_redaction_preserves_surrounding_text(prefix):
    source = f"{prefix}https://opaque-userinfo@example.invalid/private"
    assert redact_credentials(source) == (
        f"{prefix}https://[REDACTED:credential]@example.invalid/private", 1,
    )


def test_long_benign_text_and_late_uri():
    prefix = "A" * 131_072
    assert redact_credentials(prefix) == (prefix, 0)
    assert redact_credentials(prefix + " https://opaque@host") == (
        prefix + " https://[REDACTED:credential]@host", 1,
    )


def test_long_colon_text_without_uri_userinfo_keeps_later_credential_redaction():
    prefix = "https://x" + ":" * 131_072
    source = prefix + " https://opaque:part:extra@host"
    assert redact_credentials(source) == (
        prefix + " https://[REDACTED:credential]@host", 1,
    )


@pytest.mark.parametrize("prefix, wrapper", [("password=", ""), ("password is ", '"')])
def test_long_credential_value_is_removed_in_full(prefix, wrapper):
    secret = ("a" if not wrapper else "a ") * 6000 + "suffix"
    source = f"{prefix}{wrapper}{secret}{wrapper}"
    assert redact_credentials(source) == (
        f"{prefix}{wrapper}[REDACTED:credential]{wrapper}", 1,
    )


def test_redacted_uri_user_does_not_expose_password():
    source = "https://ghp_abcdefghijklmnopqrstuvwxyz:password-value@host"
    redacted, count = redact_credentials(source)
    assert redacted == "https://[REDACTED:credential]@host"
    assert count == 2
    assert redact_credentials(redacted) == (redacted, 0)
