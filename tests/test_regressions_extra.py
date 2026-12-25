"""Additional regression tests for edge cases beyond the supplied visible tests."""

import pytest

from avatars import gateway, leads, usage
from avatars.envfile import parse_env
from avatars.http import HTTPException
from avatars.tokens import count_tokens
from conftest import token


def test_config_lookup_excludes_lead_and_soft_deleted_config(db):
    assert leads.find_lead(db, "u1", "p1")["kind"] == "config"
    assert leads.find_lead(db, "u1", "p2") is None
    assert leads.find_lead(db, "u1", "p3") is None


def test_fetch_leads_requires_matching_authenticated_owner(ctx):
    with pytest.raises(HTTPException) as missing:
        gateway.dispatch(ctx, "GET", "/v2/fetch-lead-data",
                         {"user_id": "u1", "project_id": "p1"})
    assert missing.value.status_code == 401

    with pytest.raises(HTTPException) as mismatch:
        gateway.dispatch(ctx, "GET", "/v2/fetch-lead-data",
                         {"user_id": "u2", "project_id": "p9"},
                         headers=token("u1"))
    assert mismatch.value.status_code == 403


def test_gateway_accepts_case_insensitive_authorization_and_forwards_it(ctx):
    response = gateway.dispatch(
        ctx, "GET", "/v2/usage", {"user_id": "u1"},
        headers={"authorization": "Bearer sandbox.u1.ok"},
    )
    assert response.status_code == 200


def test_env_parser_handles_crlf_comments_and_equals():
    assert parse_env(' A = "x=y"\r\n# comment\r\nB=2\r\n\r\n') == {
        "A": "x=y", "B": "2"
    }


def test_token_count_handles_empty_and_multiple_messages():
    assert count_tokens([]) == 0
    assert count_tokens(["hello world", "pricing please"]) == 6


def test_usage_is_tenant_scoped_when_project_ids_overlap(ctx):
    ctx["db"]["projects"].insert_one({"user_id": "u2", "project_id": "p1"})
    ctx["db"]["messages"].insert_one({
        "user_id": "u2", "project_id": "p1", "text": "other tenant secret"
    })
    before = ctx["db"]["messages"].calls
    result = usage.user_usage(ctx["db"], "u1", token("u1")).json()
    assert result["projects"][0]["messages"] == 3
    assert ctx["db"]["messages"].calls - before == 1
