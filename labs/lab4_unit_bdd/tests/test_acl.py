"""Классические юнит-тесты ACL (pytest)."""
import pytest

from main import can_read, can_write, grant

OWNER = "alice"


@pytest.fixture
def acl():
    return {"read": {"bob"}, "write": {"carol"}, "admin": {"dave"}}


# ---------- can_read ----------
def test_owner_can_read_even_with_empty_acl():
    assert can_read(OWNER, {}, OWNER) is True


@pytest.mark.parametrize("user", ["bob", "carol", "dave"])
def test_read_write_admin_can_read(acl, user):
    assert can_read(OWNER, acl, user) is True


def test_stranger_cannot_read(acl):
    assert can_read(OWNER, acl, "mallory") is False


def test_can_read_tolerates_missing_role_keys():
    assert can_read(OWNER, {"read": {"bob"}}, "bob") is True
    assert can_read(OWNER, {"read": {"bob"}}, "zed") is False


# ---------- can_write ----------
def test_owner_can_write_even_with_empty_acl():
    assert can_write(OWNER, {}, OWNER) is True


@pytest.mark.parametrize("user", ["carol", "dave"])
def test_write_and_admin_can_write(acl, user):
    assert can_write(OWNER, acl, user) is True


def test_read_only_user_cannot_write(acl):
    assert can_write(OWNER, acl, "bob") is False


def test_stranger_cannot_write(acl):
    assert can_write(OWNER, acl, "mallory") is False


# ---------- grant ----------
@pytest.mark.parametrize("role", ["read", "write", "admin"])
def test_grant_adds_user_to_role(role):
    acl = {}
    grant(acl, role, "erin")
    assert "erin" in acl[role]


def test_grant_keeps_existing_users(acl):
    grant(acl, "read", "erin")
    assert acl["read"] == {"bob", "erin"}


def test_grant_is_idempotent(acl):
    grant(acl, "read", "bob")
    grant(acl, "read", "bob")
    assert acl["read"] == {"bob"}


@pytest.mark.parametrize("role", ["owner", "root", "", "READ"])
def test_grant_unknown_role_raises(acl, role):
    with pytest.raises(ValueError):
        grant(acl, role, "erin")


def test_failed_grant_does_not_change_acl(acl):
    before = {k: set(v) for k, v in acl.items()}
    with pytest.raises(ValueError):
        grant(acl, "superuser", "erin")
    assert acl == before


def test_grant_then_check_integration():
    acl = {}
    assert can_write(OWNER, acl, "erin") is False
    grant(acl, "write", "erin")
    assert can_write(OWNER, acl, "erin") is True
    assert can_read(OWNER, acl, "erin") is True
